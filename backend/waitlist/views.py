import logging

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import WaitlistSignup
from .serializers import WaitlistSignupSerializer

logger = logging.getLogger(__name__)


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
        email = fields.pop("email")
        # get_or_create is safe against double clicks thanks to the unique constraint.
        signup, created = WaitlistSignup.objects.get_or_create(email=email, defaults=fields)
        if not created:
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

        # Hook point for confirmation email / email marketing sync (run it when `created`).
        return Response({"ok": True}, status=status.HTTP_200_OK)
