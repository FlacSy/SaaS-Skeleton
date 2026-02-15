from datetime import datetime

from pydantic import BaseModel

from core.schemas.subscription_schema import Plan


class SubscriptionResponse(BaseModel):
    id: int
    tenant_id: int
    plan: str
    status: str
    trial_ends_at: datetime | None
    current_period_end: datetime | None

    model_config = {"from_attributes": True}


class TrialStatusResponse(BaseModel):
    in_trial: bool
    trial_ends_at: datetime | None
    days_remaining: int | None


class CreateSubscriptionRequest(BaseModel):
    plan: Plan = Plan.PRO


class StartTrialResponse(BaseModel):
    success: bool
    trial_ends_at: datetime | None
    message: str
