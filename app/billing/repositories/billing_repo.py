from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.schemas import Subscription


class BillingRepo:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_subscription_by_tenant(self, tenant_id: int) -> Subscription | None:
        result = await self.db.execute(
            select(Subscription).where(Subscription.tenant_id == tenant_id)
        )
        return result.scalar_one_or_none()

    async def create_subscription(
        self,
        tenant_id: int,
        plan: str,
        status: str,
        stripe_customer_id: str | None = None,
        stripe_subscription_id: str | None = None,
        trial_ends_at: datetime | None = None,
        current_period_end: datetime | None = None,
    ) -> Subscription:
        sub = Subscription(
            tenant_id=tenant_id,
            plan=plan,
            status=status,
            stripe_customer_id=stripe_customer_id,
            stripe_subscription_id=stripe_subscription_id,
            trial_ends_at=trial_ends_at,
            current_period_end=current_period_end,
        )
        self.db.add(sub)
        await self.db.commit()
        await self.db.refresh(sub)
        return sub

    async def update_subscription(
        self,
        subscription: Subscription,
        plan: str | None = None,
        status: str | None = None,
        stripe_customer_id: str | None = None,
        stripe_subscription_id: str | None = None,
        trial_ends_at: datetime | None = None,
        current_period_end: datetime | None = None,
    ) -> Subscription:
        if plan is not None:
            subscription.plan = plan
        if status is not None:
            subscription.status = status
        if stripe_customer_id is not None:
            subscription.stripe_customer_id = stripe_customer_id
        if stripe_subscription_id is not None:
            subscription.stripe_subscription_id = stripe_subscription_id
        if trial_ends_at is not None:
            subscription.trial_ends_at = trial_ends_at
        if current_period_end is not None:
            subscription.current_period_end = current_period_end
        await self.db.commit()
        await self.db.refresh(subscription)
        return subscription
