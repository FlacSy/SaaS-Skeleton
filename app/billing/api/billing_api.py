from fastapi import APIRouter, Depends, HTTPException

from app.auth.core.deps import get_current_user, get_tenant_id
from app.billing.dependencies import get_billing_service
from app.billing.models.billing_model import (
    CreateSubscriptionRequest,
    StartTrialResponse,
    SubscriptionResponse,
    TrialStatusResponse,
)
from app.billing.services.billing_service import BillingService
from core.schemas import User

router = APIRouter(prefix="/billing", tags=["Billing"])


@router.get("/subscription", response_model=SubscriptionResponse | None)
async def get_subscription(
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    """Текущая подписка tenant пользователя."""
    sub = await service.get_subscription(tenant_id)
    if not sub:
        return None
    return service._subscription_to_response(sub)


@router.post("/subscription", response_model=SubscriptionResponse)
async def create_subscription(
    data: CreateSubscriptionRequest,
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    """Оформить подписку (Pro и выше)."""
    try:
        return await service.create_subscription(tenant_id, data.plan)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/trial", response_model=TrialStatusResponse)
async def get_trial_status(
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    """Статус trial-периода."""
    return await service.get_trial_status(tenant_id)


@router.post("/trial/start", response_model=StartTrialResponse)
async def start_trial(
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    """Начать trial на 14 дней."""
    try:
        return await service.start_trial(tenant_id, trial_days=14)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
