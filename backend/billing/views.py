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

from . import pay, stripe_api, webhooks
from .models import PayRequest, Subscription

log = logging.getLogger(__name__)
OFF = {"detail": "Payments aren't available yet.", "code": "billing_off"}
FAILED = {"detail": "We couldn't reach the payment service. Please try again.", "code": "billing_error"}


def _first(user):
    return (user.first_name or "").strip() or "Your parent"


def billing_payload(user):
    sub = Subscription.objects.filter(user=user).select_related("payer").first()
    founding = bool(getattr(getattr(user, "profile", None), "founding_100", False))
    paid = bool(sub and sub.active)
    paid_by_other = bool(sub and sub.payer_id and sub.payer_id != user.pk)
    out = {
        "pro": has_pro(user),
        "source": "founding_100" if founding else ("stripe" if paid else None),
        "status": sub.status if sub else "",
        "current_period_end": sub.current_period_end.isoformat() if sub and sub.current_period_end else None,
        "cancel_at_period_end": bool(sub and sub.cancel_at_period_end),
        "can_manage": bool(sub and sub.stripe_customer_id and not paid_by_other),
        "paid_by": _first(sub.payer) if paid and paid_by_other and sub.payer else None,
        "available": stripe_api.configured(),
        "price": {"amount": stripe_api.PRO_AMOUNT_CENTS, "currency": "usd", "interval": "month"},
    }
    if getattr(getattr(user, "profile", None), "role", "") == "parent":
        out["paying_for"] = [
            {"name": (s.user.first_name or "Your student"), "active": s.active, "status": s.status,
             "current_period_end": s.current_period_end.isoformat() if s.current_period_end else None,
             "cancel_at_period_end": s.cancel_at_period_end}
            for s in Subscription.objects.filter(payer=user).select_related("user")
        ]
        out["can_manage"] = any(True for _ in Subscription.objects.filter(payer=user).exclude(stripe_customer_id="")[:1])
    return out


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
        user = request.user
        if getattr(getattr(user, "profile", None), "role", "") == "parent":
            sub = Subscription.objects.filter(payer=user).exclude(stripe_customer_id="").first()
        else:
            sub = Subscription.objects.filter(user=user).exclude(stripe_customer_id="").first()
            if sub and sub.payer_id and sub.payer_id != user.pk:
                return Response({"detail": "Your parent manages this subscription."}, status=400)
        if not sub:
            return Response({"detail": "There's no subscription to manage."}, status=400)
        try:
            portal = stripe_api.call("POST", "billing_portal/sessions", {
                "customer": sub.stripe_customer_id,
                "return_url": f"{settings.SITE_URL}/{'parent' if sub.payer_id == user.pk else 'app'}/settings#subscription"})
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


# ---------- B2: ask a parent to pay ----------


def _role(user):
    return getattr(getattr(user, "profile", None), "role", "")


def ask_payload(req):
    if req is None:
        return None
    return {"status": pay.state(req), "note": req.note, "created": req.created_at.isoformat(), "expires": req.expires_at.isoformat()}


class AskView(APIView):
    """Student side. GET: their latest link (the token itself is never stored, so it's shown only once).
    POST {note}: a new link, which replaces any open one. POST {cancel: true}: turn the open link off."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_account"

    def get_throttles(self):
        return super().get_throttles() if self.request.method == "POST" else []

    def get(self, request):
        return Response({"request": ask_payload(PayRequest.objects.filter(student=request.user).first())})

    def post(self, request):
        user = request.user
        if _role(user) in ("", "parent"):
            return Response({"detail": "Only student accounts can ask a parent to pay."}, status=403)
        if request.data.get("cancel"):
            PayRequest.objects.filter(student=user, status=PayRequest.Status.OPEN).update(status=PayRequest.Status.CANCELLED)
            return Response({"request": ask_payload(PayRequest.objects.filter(student=user).first())})
        if not user.profile.email_verified:
            return Response({"detail": "Verify your email first."}, status=403)
        if has_pro(user):
            return Response({"detail": "You already have Pro.", "code": "already_pro"}, status=400)
        req, token = pay.create(user, request.data.get("note"))
        return Response({"request": ask_payload(req), "url": f"{settings.SITE_URL}/pay/{token}"}, status=201)


class PayPreviewView(APIView):
    """GET /api/billing/pay/<token>/ for whoever opens the link, signed in. Shows the student's first name
    and note, never their email."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, token):
        req = pay.find(token)
        if req is None:
            return Response({"detail": "This link doesn't work. Ask your student to send a new one.", "code": "bad_link"}, status=404)
        student = req.student
        is_parent = _role(request.user) == "parent"
        st = pay.state(req)
        return Response({
            "student": student.first_name or "Your student",
            "note": req.note,
            "status": st,
            "student_has_pro": has_pro(student),
            "paid_by_you": req.paid_by_id == request.user.pk,
            "can_pay": is_parent and st == "open" and not has_pro(student) and stripe_api.configured(),
            "is_parent": is_parent,
            "available": stripe_api.configured(),
            "price": {"amount": stripe_api.PRO_AMOUNT_CENTS, "currency": "usd", "interval": "month"},
        })


class PayCheckoutView(APIView):
    """POST /api/billing/pay/<token>/checkout/ -> {url}. A verified parent pays for the student's Pro.
    Grants nothing itself: the webhook does, for the student named in server-set metadata."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_account"

    def post(self, request, token):
        parent = request.user
        if not stripe_api.configured():
            return Response(OFF, status=503)
        if _role(parent) != "parent":
            return Response({"detail": "Sign in with a parent account to pay."}, status=403)
        if not parent.profile.email_verified:
            return Response({"detail": "Verify your email before paying."}, status=403)
        req = pay.find(token)
        if req is None or pay.state(req) != "open":
            return Response({"detail": "This link doesn't work anymore. Ask your student to send a new one.", "code": "bad_link"}, status=400)
        if has_pro(req.student):
            return Response({"detail": "Your student already has Pro.", "code": "already_pro"}, status=400)
        ids = {"user_id": str(req.student_id), "payer_id": str(parent.pk), "pay_request": str(req.pk)}
        params = {
            "mode": "subscription",
            "line_items": [{"price": None, "quantity": 1}],
            "client_reference_id": str(req.student_id),
            "metadata": ids,
            "subscription_data": {"metadata": ids},
            "success_url": f"{settings.SITE_URL}/pay/{token}?checkout=success",
            "cancel_url": f"{settings.SITE_URL}/pay/{token}",
        }
        own = Subscription.objects.filter(payer=parent).exclude(stripe_customer_id="").first()
        if own:
            params["customer"] = own.stripe_customer_id
        else:
            params["customer_email"] = parent.email
        try:
            params["line_items"][0]["price"] = stripe_api.pro_price_id()
            session = stripe_api.call("POST", "checkout/sessions", params)
        except stripe_api.StripeError:
            return Response(FAILED, status=502)
        return Response({"url": session.get("url")})
