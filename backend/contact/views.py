import logging

from django.conf import settings
from django.core.mail import send_mail
from rest_framework import serializers, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import ContactMessage

logger = logging.getLogger(__name__)


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "topic", "message"]


class ContactView(APIView):
    """POST /api/contact/ -> 201 {"ok": true}. Stored in the admin; emailed to CONTACT_NOTIFY_EMAIL if set."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "contact"

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        SessionAuthentication().enforce_csrf(request)

    def post(self, request):
        ser = ContactSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        msg = ser.save()
        if settings.CONTACT_NOTIFY_EMAIL:
            try:
                send_mail(
                    subject=f"[Aptora contact] {msg.topic} from {msg.name}",
                    message=f"From: {msg.name} <{msg.email}>\nTopic: {msg.topic}\n\n{msg.message}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.CONTACT_NOTIFY_EMAIL],
                    fail_silently=False,
                )
            except Exception:  # The message is saved either way.
                logger.exception("Could not email contact message %s", msg.pk)
        return Response({"ok": True}, status=status.HTTP_201_CREATED)
