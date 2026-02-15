from datetime import datetime, timedelta, timezone

from .base import CreateCustomerResult, CreateSubscriptionResult, PaymentProvider


class MockPaymentProvider(PaymentProvider):
    """Mock платёжный провайдер для разработки и тестов (без Stripe API)."""

    def create_customer(self, email: str, name: str | None = None) -> CreateCustomerResult:
        return CreateCustomerResult(customer_id=f"cus_mock_{email.replace('@', '_')}", email=email)

    def create_subscription(
        self, customer_id: str, price_id: str, trial_days: int = 0
    ) -> CreateSubscriptionResult:
        period_end = datetime.now(timezone.utc) + timedelta(days=30)
        if trial_days > 0:
            return CreateSubscriptionResult(
                subscription_id=f"sub_mock_{customer_id}",
                status="trialing",
                current_period_end=datetime.now(timezone.utc) + timedelta(days=trial_days),
            )
        return CreateSubscriptionResult(
            subscription_id=f"sub_mock_{customer_id}",
            status="active",
            current_period_end=period_end,
        )
