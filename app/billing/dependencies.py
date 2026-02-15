from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.billing.repositories.billing_repo import BillingRepo
from app.billing.services.billing_service import BillingService
from core.database import get_db


def get_billing_repo(db: AsyncSession = Depends(get_db)) -> BillingRepo:
    """
    Создаёт и возвращает экземпляр репозитория billing.

    Аргументы:
        db (AsyncSession): Асинхронная сессия базы данных.

    Возвращает:
        BillingRepo: Репозиторий billing с доступом к базе данных.
    """
    return BillingRepo(db)


def get_billing_service(
    billing_repo: BillingRepo = Depends(get_billing_repo),
) -> BillingService:
    """
    Создаёт и возвращает экземпляр сервиса billing.

    Аргументы:
        billing_repo (BillingRepo): Репозиторий billing.

    Возвращает:
        BillingService: Сервис billing для бизнес-логики.
    """
    return BillingService(billing_repo)
