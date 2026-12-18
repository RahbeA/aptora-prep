import datetime as dt
import json
import logging
import time

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.entitlements import has_pro

from . import stripe_api, webhooks
from .cancel import GONE
from .models import Subscription

log = logging.getLogger(__name__)
OFF = {"detail": "Payments aren't available yet.", "code": "billing_off"}
FAILED = {"detail": "We couldn't reach the payment service. Please try again.", "code": "billing_error"}
CHECKOUT_MINUTES = 31  # Stripe's shortest Checkout lifetime is 30 minutes
WEBHOOK_MAX_BYTES = 256 * 1024  # Stripe events can be larger than the site-wide 16 KB cap
PRICE_CACHE = "billing:pro_price"


def display_price():
    """The Pro price shown in the app: read from the configured Stripe price (cached for an hour), falling
    back to the launch price if Stripe can't be asked."""
    fallback = {"amount": stripe_api.PRO_AMOUNT_CENTS, "currency": "usd", "interval": "month"}
    if not stripe_api.configured():
        return fallback
    cached = cache.get(PRICE_CACHE)
    if cached:
        return cached
    price = fallback
    try:
        p = stripe_api.call("GET", f"prices/{stripe_api.pro_price_id()}")
        if isinstance(p.get("unit_amount"), int):
            price = {"amount": p["unit_amount"], "currency": str(p.get("currency") or "usd"),
                     "interval": str((p.get("recurring") or {}).get("interval") or "month")}
        cache.set(PRICE_CACHE, price, 3600)
    except stripe_api.StripeError:
        cache.set(PRICE_CACHE, price, 300)
    return price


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
        "price": display_price(),
        # The subscriber's own price while they're on a paid plan (None if Stripe didn't send it).
        "subscribed_price": sub.price if paid else None,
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
        site = settings.SITE_URL
        params = {
            "mode": "subscription",
            "line_items": [{"price": None, "quantity": 1}],
            "client_reference_id": str(user.pk),
            "metadata": {"user_id": str(user.pk), stripe_api.ENV_KEY: stripe_api.env_marker()},
            "subscription_data": {"metadata": {"user_id": str(user.pk), stripe_api.ENV_KEY: stripe_api.env_marker()}},
            "success_url": f"{site}/app/settings?checkout=success#subscription",
            "cancel_url": f"{site}/app/settings?checkout=cancel#subscription",
        }
        with transaction.atomic():
            # The row lock makes a double click or a second tab wait here, then see the open session.
            sub, _ = Subscription.objects.select_for_update().get_or_create(user=user)
            if sub.open_checkout():
                return Response({"detail": "You already have a checkout open. Finish paying there, or try again "
                                           "once it expires.", "code": "checkout_open", "url": sub.checkout_url}, status=409)
            if sub.stripe_subscription_id and sub.status not in GONE:
                # Paid, or just paid and the subscription events haven't arrived yet (status still empty).
                return Response({"detail": "You already have a Pro subscription. Manage it under Manage subscription, "
                                           "or try again in a few minutes if you just paid.",
                                 "code": "subscription_exists"}, status=409)
            try:
                if not sub.stripe_customer_id:
                    # One Stripe customer per user, made before Checkout and always passed to it, so two
                    # Checkouts can never make two customers.
                    customer = stripe_api.call("POST", "customers", {"email": user.email, "metadata": {"user_id": str(user.pk), stripe_api.ENV_KEY: stripe_api.env_marker()}},
                                               idempotency_key=f"aptora-customer-{user.pk}")
                    sub.stripe_customer_id = str(customer["id"])[:64]
                    sub.save(update_fields=["stripe_customer_id", "updated_at"])
                params["customer"] = sub.stripe_customer_id
                params["expires_at"] = int(time.time()) + CHECKOUT_MINUTES * 60
                params["line_items"][0]["price"] = stripe_api.pro_price_id()
                session = stripe_api.call("POST", "checkout/sessions", params)
            except (stripe_api.StripeError, KeyError, TypeError):
                return Response(FAILED, status=502)
            sub.checkout_session_id = str(session.get("id") or "")[:80]
            sub.checkout_url = str(session.get("url") or "")
            sub.checkout_expires_at = timezone.now() + dt.timedelta(minutes=CHECKOUT_MINUTES)
            sub.save(update_fields=["checkout_session_id", "checkout_url", "checkout_expires_at", "updated_at"])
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
        # The user's own row: the customer whose subscription is live, which is the one Checkout used.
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
        try:
            size = int(request.META.get("CONTENT_LENGTH") or 0)
        except ValueError:
            size = 0
        if size > WEBHOOK_MAX_BYTES:
            return Response({"detail": "Payload too large."}, status=413)
        # Read the stream directly: request.body enforces the site-wide 16 KB DATA_UPLOAD_MAX_MEMORY_SIZE.
        payload = request._request.read(WEBHOOK_MAX_BYTES + 1)
        if len(payload) > WEBHOOK_MAX_BYTES:
            return Response({"detail": "Payload too large."}, status=413)
        if not secret or not stripe_api.verify_signature(payload, request.headers.get("Stripe-Signature", ""), secret):
            return Response({"detail": "Invalid signature."}, status=400)
        try:
            event = json.loads(payload.decode())
        except (UnicodeDecodeError, ValueError):
            return Response({"detail": "Invalid payload."}, status=400)
        if not isinstance(event, dict):
            return Response({"detail": "Invalid payload."}, status=400)
        try:
            return Response({"result": webhooks.handle(event)})
        except webhooks.MustRetry:
            return Response({"detail": "Try again later."}, status=503)  # nothing saved; Stripe retries
