from django.core.management.base import BaseCommand, CommandError

from billing import stripe_api


class Command(BaseCommand):
    help = "Create the Aptora Pro product and its $25/month price in Stripe test mode (idempotent)."

    def handle(self, *args, **opts):
        if not stripe_api.key_allowed():
            raise CommandError("Set STRIPE_SECRET_KEY to a test key (sk_test_...).")
        try:
            found = stripe_api.call("GET", "prices", {"lookup_keys": [stripe_api.PRO_LOOKUP_KEY], "active": True, "limit": 1})
            if found.get("data"):
                self.stdout.write(f"Pro price exists: {found['data'][0]['id']}")
                return
            product = stripe_api.call("POST", "products", {"name": "Aptora Pro"}, idempotency_key="aptora-pro-product")
            price = stripe_api.call("POST", "prices", {
                "product": product["id"], "unit_amount": stripe_api.PRO_AMOUNT_CENTS, "currency": "usd",
                "recurring": {"interval": "month"}, "lookup_key": stripe_api.PRO_LOOKUP_KEY,
            }, idempotency_key="aptora-pro-price-monthly")
        except stripe_api.StripeError as e:
            raise CommandError(f"Stripe request failed: {e}") from None
        self.stdout.write(f"Created Pro price {price['id']}. Optionally set STRIPE_PRICE_PRO to it.")
