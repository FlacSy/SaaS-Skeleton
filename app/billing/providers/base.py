from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass
class CreateCustomerResult:
    customer_id: str
    email: str | None = None


@dataclass
class CreateSubscriptionResult:
    subscription_id: str
    status: str
    current_period_end: datetime | None = None


class PaymentProvider(ABC):
    """Абстракция платёжного провайдера (Stripe, Mock)."""

    @abstractmethod
    def create_customer(self, email: str, name: str | None = None) -> CreateCustomerResult:
        pass

    @abstractmethod
    def create_subscription(
        self, customer_id: str, price_id: str, trial_days: int = 0
    ) -> CreateSubscriptionResult:
        pass
