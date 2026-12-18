import re

from rest_framework import serializers

from .models import WaitlistSignup


class WaitlistSignupSerializer(serializers.ModelSerializer):
    # Declared by hand so DRF does not add a uniqueness validator. A repeat signup
    # must look identical to a new one, or the endpoint would reveal who is on the list.
    email = serializers.EmailField(max_length=254)
    # Attribution (utm_*, ref, series, ep, landing_path, referrer) is not a serializer field: the view
    # cleans and caps it with accounts.attribution, so an odd UTM never costs us a signup.

    class Meta:
        model = WaitlistSignup
        fields = [
            "first_name",
            "email",
            "role",
            "signup_location",
            "source_content",
            "source_score",
        ]

    def validate_email(self, value):
        return value.strip().lower()

    def validate_source_content(self, value):
        # Only a short slug: letters, digits, "_" and "-".
        value = value.strip().lower()
        if value and not re.fullmatch(r"[a-z0-9_-]{1,40}", value):
            raise serializers.ValidationError("Invalid content key.")
        return value
