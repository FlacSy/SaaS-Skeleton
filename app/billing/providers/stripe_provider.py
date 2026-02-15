from datetime import datetime
from typing import TYPE_CHECKING

from core.config import config

from .base import CreateCustomerResult, CreateSubscriptionResult, PaymentProvider
from .mock_provider import MockPaymentProvider

if TYPE_CHECKING:
    pass


def get_payment_provider() -> PaymentProvider:
    """Возвращает Stripe или Mock в зависимости от наличия STRIPE_SECRET_KEY."""
    key = config.billing.stripe_secret_key if config.billing else None
    if key and key.startswith("sk_"):
        try:
            import stripe

            stripe.api_key = key
            return StripePaymentProvider()
        except ImportError:
            pass
    return MockPaymentProvider()


class StripePaymentProvider(PaymentProvider):
    """Stripe API (sandbox/test mode: sk_test_*)."""

    def create_customer(self, email: str, name: str | None = None) -> CreateCustomerResult:
        import stripe

        customer = stripe.Customer.create(email=email, name=name or "")
        return CreateCustomerResult(customer_id=customer.id, email=email)

    def create_subscription(
        self, customer_id: str, price_id: str, trial_days: int = 0
    ) -> CreateSubscriptionResult:
        import stripe

        params = {"customer": customer_id, "items": [{"price": price_id}]}
        if trial_days > 0:
            params["trial_period_days"] = trial_days

        sub = stripe.Subscription.create(**params)
        period_end = None
        if sub.current_period_end:
            period_end = datetime.utcfromtimestamp(sub.current_period_end)
        return CreateSubscriptionResult(
            subscription_id=sub.id,
            status=sub.status,
            current_period_end=period_end,
        )
