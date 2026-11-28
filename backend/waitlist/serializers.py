from rest_framework import serializers

from .models import WaitlistSignup


class WaitlistSignupSerializer(serializers.ModelSerializer):
    # Declared by hand so DRF does not add a uniqueness validator. A repeat signup
    # must look identical to a new one, or the endpoint would reveal who is on the list.
    email = serializers.EmailField(max_length=254)

    class Meta:
        model = WaitlistSignup
        fields = [
            "first_name",
            "email",
            "role",
            "signup_location",
            "utm_source",
            "utm_medium",
            "utm_campaign",
            "referrer",
            "referred_by_code",
        ]

    def validate_email(self, value):
        return value.strip().lower()
