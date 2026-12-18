import logging

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts import attribution
from analytics import track

from .founding import assign as assign_founding
from .models import WaitlistSignup
from .notify import notify_new_signup
from .serializers import WaitlistSignupSerializer

logger = logging.getLogger(__name__)


def waitlist_attribution(request, data):
    """First-touch values from the body (the form sends them), else from the same-site cookie.

    The body's `ref` is also accepted under its older name `referred_by_code`.
    """
    body = {name: data.get(name) for name in attribution.FIELDS}
    body["ref"] = body["ref"] or data.get("referred_by_code")
    found = attribution.clean(body)
    if not any(found.values()):
        found = attribution.safe_from_cookie(request)
    found["referred_by_code"] = found.pop("ref")
    return found


class WaitlistSignupView(APIView):
    """POST /api/waitlist/ - public, write only."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "waitlist"

    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}

        # Honeypot: people never see this field. Answer with an error, not a fake success,
        # so a real person caught by autofill is told their signup did not go through.
        if data.get("company"):
            logger.warning("Waitlist honeypot triggered")
            return Response(
                {"ok": False, "detail": "We couldn't accept that submission. Reload and try again."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = WaitlistSignupSerializer(data=data)
        if not serializer.is_valid():
            return Response(
                {"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST
            )

        fields = dict(serializer.validated_data)
        fields.update(waitlist_attribution(request, data))
        email = fields.pop("email")
        # get_or_create is safe against double clicks thanks to the unique constraint.
        signup, created = WaitlistSignup.objects.get_or_create(email=email, defaults=fields)
        if created:
            assign_founding()
            notify_new_signup(signup)
            # No account yet, so the first touch goes in props (never the name or email).
            track("waitlist_join", None, {
                "role": signup.role, "location": signup.signup_location, "content": signup.source_content,
                "utm_source": signup.utm_source, "series": signup.series, "ep": signup.ep,
            })
        else:
            # Fill in blanks only, so the first role and first content source are kept.
            changed = [
                name
                for name in ("role", "source_content", "source_score")
                if fields.get(name) and not getattr(signup, name)
            ]
            if "source_content" in changed and "source_score" not in changed:
                changed.append("source_score")  # keep the score paired with its content
            for name in changed:
                setattr(signup, name, fields.get(name, ""))
            if changed:
                signup.save(update_fields=changed)

        return Response({"ok": True}, status=status.HTTP_200_OK)
