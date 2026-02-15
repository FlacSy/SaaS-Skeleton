from datetime import datetime, timedelta, timezone

from app.billing.providers import get_payment_provider
from app.billing.repositories.billing_repo import BillingRepo
from core.schemas.subscription_schema import Plan, SubscriptionStatus


class BillingService:
    def __init__(self, billing_repo: BillingRepo):
        self.billing_repo = billing_repo
        self._provider = get_payment_provider()

    async def get_subscription(self, tenant_id: int):
        return await self.billing_repo.get_subscription_by_tenant(tenant_id)

    def _subscription_to_response(self, sub):
        from app.billing.models.billing_model import SubscriptionResponse

        return SubscriptionResponse(
            id=sub.id,
            tenant_id=sub.tenant_id,
            plan=sub.plan,
            status=sub.status,
            trial_ends_at=sub.trial_ends_at,
            current_period_end=sub.current_period_end,
        )

    async def get_or_create_subscription(self, tenant_id: int, plan: Plan = Plan.FREE):
        sub = await self.billing_repo.get_subscription_by_tenant(tenant_id)
        if sub:
            return self._subscription_to_response(sub)
        sub = await self.billing_repo.create_subscription(
            tenant_id=tenant_id,
            plan=plan.value,
            status=SubscriptionStatus.ACTIVE.value,
        )
        return self._subscription_to_response(sub)

    async def create_subscription(self, tenant_id: int, plan: Plan):
        existing = await self.billing_repo.get_subscription_by_tenant(tenant_id)
        if existing and existing.plan != Plan.FREE.value:
            raise ValueError("У tenant уже есть активная подписка")

        from core.config import config

        price_id = config.billing.stripe_price_pro if config.billing else "price_mock"
        customer = self._provider.create_customer(email=f"tenant_{tenant_id}@billing.local")
        result = self._provider.create_subscription(customer.customer_id, price_id, trial_days=0)

        if existing:
            sub = await self.billing_repo.update_subscription(
                existing,
                plan=plan.value,
                status=result.status,
                stripe_customer_id=customer.customer_id,
                stripe_subscription_id=result.subscription_id,
                current_period_end=result.current_period_end,
            )
        else:
            sub = await self.billing_repo.create_subscription(
                tenant_id=tenant_id,
                plan=plan.value,
                status=result.status,
                stripe_customer_id=customer.customer_id,
                stripe_subscription_id=result.subscription_id,
                current_period_end=result.current_period_end,
            )
        return self._subscription_to_response(sub)

    async def get_trial_status(self, tenant_id: int):
        from app.billing.models.billing_model import TrialStatusResponse

        sub = await self.billing_repo.get_subscription_by_tenant(tenant_id)
        if not sub or not sub.trial_ends_at:
            return TrialStatusResponse(in_trial=False, trial_ends_at=None, days_remaining=None)
        now = datetime.now(timezone.utc)
        if sub.trial_ends_at <= now:
            return TrialStatusResponse(
                in_trial=False, trial_ends_at=sub.trial_ends_at, days_remaining=0
            )
        delta = sub.trial_ends_at - now
        return TrialStatusResponse(
            in_trial=True,
            trial_ends_at=sub.trial_ends_at,
            days_remaining=delta.days,
        )

    async def start_trial(self, tenant_id: int, trial_days: int = 14):
        from app.billing.models.billing_model import StartTrialResponse

        sub = await self.billing_repo.get_subscription_by_tenant(tenant_id)
        if sub and sub.trial_ends_at and sub.status == SubscriptionStatus.TRIALING.value:
            raise ValueError("Trial уже активен")

        trial_end = datetime.now(timezone.utc) + timedelta(days=trial_days)
        if sub:
            await self.billing_repo.update_subscription(
                sub,
                plan=Plan.TRIAL.value,
                status=SubscriptionStatus.TRIALING.value,
                trial_ends_at=trial_end,
            )
        else:
            await self.billing_repo.create_subscription(
                tenant_id=tenant_id,
                plan=Plan.TRIAL.value,
                status=SubscriptionStatus.TRIALING.value,
                trial_ends_at=trial_end,
            )
        return StartTrialResponse(
            success=True,
            trial_ends_at=trial_end,
            message=f"Trial на {trial_days} дней активирован",
        )
