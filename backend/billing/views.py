import json
import logging

from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.entitlements import has_pro

from . import stripe_api, webhooks
from .models import Subscription

log = logging.getLogger(__name__)
OFF = {"detail": "Payments aren't available yet.", "code": "billing_off"}
FAILED = {"detail": "We couldn't reach the payment service. Please try again.", "code": "billing_error"}


def billing_payload(user):
    sub = Subscription.objects.filter(user=user).first()
    founding = bool(getattr(getattr(user, "profile", None), "founding_100", False))
    paid = bool(sub and sub.active)
    return {
        "pro": has_pro(user),
        "source": "founding_100" if founding else ("stripe" if paid else None),
        "status": sub.status if sub else "",
        "current_period_end": sub.current_period_end.isoformat() if sub and sub.current_period_end else None,
        "cancel_at_period_end": bool(sub and sub.cancel_at_period_end),
        "can_manage": bool(sub and sub.stripe_customer_id),
        "available": stripe_api.configured(),
        "price": {"amount": stripe_api.PRO_AMOUNT_CENTS, "currency": "usd", "interval": "month"},
    }


class BillingView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(billing_payload(request.user))


class CheckoutView(APIView):
    """POST /api/billing/checkout/ -> {url} of a Stripe Checkout page for Pro. Grants nothing itself:
    Pro starts when the verified webhook for the subscription arrives."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_account"

    def post(self, request):
        user = request.user
        profile = getattr(user, "profile", None)
        if not stripe_api.configured():  # includes the test-mode guard (sk_test_ unless STRIPE_LIVE_OK=1)
            return Response(OFF, status=503)
        if profile is None or profile.role == "parent":
            return Response({"detail": "Pro is for student accounts."}, status=403)
        if not profile.email_verified:
            return Response({"detail": "Verify your email before upgrading."}, status=403)
        if has_pro(user):
            return Response({"detail": "You already have Pro.", "code": "already_pro"}, status=400)
        sub = Subscription.objects.filter(user=user).first()
        site = settings.SITE_URL
        params = {
            "mode": "subscription",
            "line_items": [{"price": None, "quantity": 1}],
            "client_reference_id": str(user.pk),
            "metadata": {"user_id": str(user.pk)},
            "subscription_data": {"metadata": {"user_id": str(user.pk)}},
            "success_url": f"{site}/app/settings?checkout=success#subscription",
            "cancel_url": f"{site}/app/settings?checkout=cancel#subscription",
        }
        if sub and sub.stripe_customer_id:
            params["customer"] = sub.stripe_customer_id
        else:
            params["customer_email"] = user.email
        try:
            params["line_items"][0]["price"] = stripe_api.pro_price_id()
            session = stripe_api.call("POST", "checkout/sessions", params)
        except stripe_api.StripeError:
            return Response(FAILED, status=502)
        return Response({"url": session.get("url")})


class PortalView(APIView):
    """POST /api/billing/portal/ -> {url} of the Stripe customer portal (cancel, card, invoices)."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_account"

    def post(self, request):
        if not stripe_api.configured():
            return Response(OFF, status=503)
        sub = Subscription.objects.filter(user=request.user).exclude(stripe_customer_id="").first()
        if not sub:
            return Response({"detail": "There's no subscription to manage."}, status=400)
        try:
            portal = stripe_api.call("POST", "billing_portal/sessions", {
                "customer": sub.stripe_customer_id, "return_url": f"{settings.SITE_URL}/app/settings#subscription"})
        except stripe_api.StripeError:
            return Response(FAILED, status=502)
        return Response({"url": portal.get("url")})


@method_decorator(csrf_exempt, name="dispatch")
class WebhookView(APIView):
    """POST /api/billing/webhook/ from Stripe. Public by design: trust comes from the signature
    (STRIPE_WEBHOOK_SECRET), and every event id is applied at most once."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        secret = stripe_api.webhook_secret()
        payload = request.body
        if not secret or not stripe_api.verify_signature(payload, request.headers.get("Stripe-Signature", ""), secret):
            return Response({"detail": "Invalid signature."}, status=400)
        try:
            event = json.loads(payload.decode())
        except (UnicodeDecodeError, ValueError):
            return Response({"detail": "Invalid payload."}, status=400)
        if not isinstance(event, dict):
            return Response({"detail": "Invalid payload."}, status=400)
        return Response({"result": webhooks.handle(event)})
