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

from . import pay, stripe_api, webhooks
from .cancel import GONE
from .models import PayRequest, Subscription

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


def _role(user):
    return getattr(getattr(user, "profile", None), "role", "")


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
        "can_manage": bool(sub and sub.stripe_customer_id and sub.stripe_subscription_id and not (paid and paid_by_other)),
        "paid_by": _first(sub.payer) if paid and paid_by_other and sub.payer else None,
        "available": stripe_api.configured(),
        "price": display_price(),
        # The subscriber's own price while they're on a paid plan (None if Stripe didn't send it).
        "subscribed_price": sub.price if paid else None,
    }
    if _role(user) == "parent":
        out["paying_for"] = [
            {"name": (s.user.first_name or "Your student"), "active": s.active, "status": s.status,
             "current_period_end": s.current_period_end.isoformat() if s.current_period_end else None,
             "cancel_at_period_end": s.cancel_at_period_end, "price": s.price}
            for s in Subscription.objects.filter(payer=user).select_related("user")
        ]
        # The parent's own customer pays for every student; there's something to manage once they've paid for one.
        out["can_manage"] = bool(sub and sub.stripe_customer_id and Subscription.objects.filter(payer=user).exclude(stripe_subscription_id="").exists())
    return out


def ensure_customer(row, user):
    """One Stripe customer per user, made before their first Checkout and stored on their own row, so two
    Checkouts can never make two customers. `row` must be locked. Raises StripeError."""
    if not row.stripe_customer_id:
        customer = stripe_api.call("POST", "customers", {"email": user.email, "metadata": {"user_id": str(user.pk), stripe_api.ENV_KEY: stripe_api.env_marker()}},
                                   idempotency_key=f"aptora-customer-{user.pk}")
        row.stripe_customer_id = str(customer["id"])[:64]
        row.save(update_fields=["stripe_customer_id", "updated_at"])
    return row.stripe_customer_id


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
            if pay.paying_through_link(user):
                return Response({"detail": "A parent is paying for your Pro right now. If they don't finish, you can "
                                           "try again in about 30 minutes.", "code": "parent_paying"}, status=409)
            if sub.stripe_subscription_id and sub.status not in GONE:
                # Paid, or just paid and the subscription events haven't arrived yet (status still empty).
                return Response({"detail": "You already have a Pro subscription. Manage it under Manage subscription, "
                                           "or try again in a few minutes if you just paid.",
                                 "code": "subscription_exists"}, status=409)
            try:
                params["customer"] = ensure_customer(sub, user)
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
    """POST /api/billing/portal/ -> {url} of the Stripe customer portal (cancel, card, invoices) for the
    user's own customer. A parent's customer holds every student subscription they pay for."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_account"

    def post(self, request):
        if not stripe_api.configured():
            return Response(OFF, status=503)
        user = request.user
        sub = Subscription.objects.filter(user=user).exclude(stripe_customer_id="").first()
        if _role(user) != "parent" and sub and sub.active and sub.payer_id and sub.payer_id != user.pk:
            return Response({"detail": "Your parent manages this subscription."}, status=400)
        if _role(user) == "parent" and sub and not Subscription.objects.filter(payer=user).exists():
            sub = None
        if not sub:
            return Response({"detail": "There's no subscription to manage."}, status=400)
        try:
            portal = stripe_api.call("POST", "billing_portal/sessions", {
                "customer": sub.stripe_customer_id,
                "return_url": f"{settings.SITE_URL}/{'parent' if _role(user) == 'parent' else 'app'}/settings#subscription"})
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


# ---------- B2: ask a parent to pay ----------
# The link is /pay#t=<token>: the token lives in the URL fragment, which browsers never send to a server,
# put in a Referer header, or show to analytics. The page posts it in a request body.

SOMEONE_PAYING = {"detail": "Someone is already paying for this. If they don't finish, you can try again in about "
                            "30 minutes.", "code": "someone_paying"}


PARENT_PAYING = {"detail": "A parent is paying through your earlier link. If they don't finish, you can make a new "
                           "link in about 30 minutes.", "code": "parent_paying"}
STUDENT_PAYING = {"detail": "Your student has their own Pro checkout open. If they don't finish, you can try again in "
                            "about 30 minutes.", "code": "student_paying"}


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
        if not isinstance(request.data, dict):
            return Response(NOT_AN_OBJECT, status=400)
        if _role(user) in ("", "parent"):
            return Response({"detail": "Only student accounts can ask a parent to pay."}, status=403)
        cancel = request.data.get("cancel", False)
        if not isinstance(cancel, bool):  # only a JSON true turns the link off
            return Response({"cancel": ["Must be true or false."]}, status=400)
        if cancel:
            with transaction.atomic():
                pay.lock_student(user)
                for req in PayRequest.objects.select_for_update().filter(student=user, status=PayRequest.Status.OPEN):
                    out = pay.expire_link_checkout(req)  # a parent mid-payment can't finish on a canceled link
                    if out == pay.UNREACHABLE:
                        return Response(FAILED, status=502)
                    if out == pay.COMPLETED:  # the parent already paid: the link is used, not turned off
                        return Response({"detail": "A parent has just paid through this link, so Pro starts in a moment.",
                                         "code": "parent_just_paid"}, status=409)
                    req.status = PayRequest.Status.CANCELLED
                    req.save(update_fields=["status"])
            return Response({"request": ask_payload(PayRequest.objects.filter(student=user).first())})
        if not user.profile.email_verified:
            return Response({"detail": "Verify your email first."}, status=403)
        if has_pro(user):
            return Response({"detail": "You already have Pro.", "code": "already_pro"}, status=400)
        with transaction.atomic():
            pay.lock_student(user)
            if pay.paying_through_link(user):
                return Response(PARENT_PAYING, status=409)
            req, token = pay.create(user, request.data.get("note"))
        return Response({"request": ask_payload(req), "url": f"{settings.SITE_URL}/pay#t={token}"}, status=201)


NOT_AN_OBJECT = {"detail": "Send a JSON object.", "code": "bad_request"}


def _link(request):
    """The pay request a body's token names, or None. Never a 500 for an odd body."""
    data = request.data if isinstance(request.data, dict) else {}
    return pay.find(data.get("token"))


def _bad_link(status=404):
    return Response({"detail": "This link doesn't work. Ask your student to send a new one.", "code": "bad_link"}, status=status)


class PayPreviewView(APIView):
    """POST /api/billing/pay/preview/ {token}, signed in. The student's first name and note are shown
    only to parent accounts and to the student who made the link; never their email."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_account"

    def post(self, request):
        if not isinstance(request.data, dict):
            return Response(NOT_AN_OBJECT, status=400)
        req = _link(request)
        if req is None or not req.student.is_active:  # a closed or suspended student can't be paid for
            return _bad_link()
        user = request.user
        is_parent = _role(user) == "parent"
        st = pay.state(req)
        out = {"status": st, "is_parent": is_parent, "available": stripe_api.configured(), "price": display_price()}
        if not (is_parent or req.student_id == user.pk):
            return Response(out)  # no name, no note
        student = req.student
        pro = has_pro(student)
        return Response({
            **out,
            "student": student.first_name or "Your student",
            "note": req.note,
            "student_has_pro": pro,
            "paid_by_you": req.paid_by_id == user.pk,
            "can_pay": is_parent and st == "open" and not pro and stripe_api.configured(),
        })


class PayCheckoutView(APIView):
    """POST /api/billing/pay/checkout/ {token} -> {url}. A verified parent pays for the student's Pro.
    One Checkout per link at a time. Grants nothing itself: the webhook does, for the student named in
    server-set metadata."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_account"

    def post(self, request):
        parent = request.user
        if not stripe_api.configured():
            return Response(OFF, status=503)
        if _role(parent) != "parent":
            return Response({"detail": "Sign in with a parent account to pay."}, status=403)
        if not parent.profile.email_verified:
            return Response({"detail": "Verify your email before paying."}, status=403)
        if not isinstance(request.data, dict):
            return Response(NOT_AN_OBJECT, status=400)
        found = _link(request)
        if found is None or not found.student.is_active:
            return _bad_link(400)
        with transaction.atomic():
            student_row = pay.lock_student(found.student)  # first, as the student's own CheckoutView does
            req = PayRequest.objects.select_for_update().select_related("student").get(pk=found.pk)
            if pay.state(req) != "open" or not req.student.is_active:  # rechecked under the lock: a closure may have won
                return _bad_link(400)
            if has_pro(req.student):
                return Response({"detail": "Your student already has Pro.", "code": "already_pro"}, status=400)
            if student_row.open_checkout():
                return Response(STUDENT_PAYING, status=409)
            if student_row.stripe_subscription_id and student_row.status not in GONE:
                return Response({"detail": "Your student already has a Pro subscription.", "code": "subscription_exists"},
                                status=409)
            if req.open_checkout():
                if req.checkout_payer_id == parent.pk:  # their own earlier tab: send them back to it
                    return Response({"detail": "You already have a checkout open for this.", "code": "checkout_open",
                                     "url": req.checkout_url}, status=409)
                return Response(SOMEONE_PAYING, status=409)
            row, _ = Subscription.objects.select_for_update().get_or_create(user=parent)
            ids = {"user_id": str(req.student_id), "payer_id": str(parent.pk), "pay_request": str(req.pk),
                   stripe_api.ENV_KEY: stripe_api.env_marker()}
            params = {
                "mode": "subscription",
                "line_items": [{"price": None, "quantity": 1}],
                "client_reference_id": str(req.student_id),
                "metadata": ids,
                "subscription_data": {"metadata": ids},
                # No token in either URL: the page keeps it in this tab's sessionStorage.
                "success_url": f"{settings.SITE_URL}/pay?checkout=success",
                "cancel_url": f"{settings.SITE_URL}/pay",
                "expires_at": int(time.time()) + CHECKOUT_MINUTES * 60,
            }
            try:
                params["customer"] = ensure_customer(row, parent)
                params["line_items"][0]["price"] = stripe_api.pro_price_id()
                session = stripe_api.call("POST", "checkout/sessions", params)
            except (stripe_api.StripeError, KeyError, TypeError):
                return Response(FAILED, status=502)
            req.checkout_session_id = str(session.get("id") or "")[:80]
            req.checkout_url = str(session.get("url") or "")
            req.checkout_payer = parent
            req.checkout_expires_at = timezone.now() + dt.timedelta(minutes=CHECKOUT_MINUTES)
            req.save(update_fields=["checkout_session_id", "checkout_url", "checkout_payer", "checkout_expires_at"])
        return Response({"url": session.get("url")})
