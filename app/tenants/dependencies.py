from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.repositories.tenants_repo import TenantsRepo
from app.tenants.services.tenants_service import TenantsService
from core.database import get_db


def get_tenants_repo(db: AsyncSession = Depends(get_db)) -> TenantsRepo:
    """
    Создаёт и возвращает экземпляр репозитория tenants.

    Аргументы:
        db (AsyncSession): Асинхронная сессия базы данных.

    Возвращает:
        TenantsRepo: Репозиторий tenants с доступом к базе данных.
    """
    return TenantsRepo(db)


def get_tenants_service(
    tenants_repo: TenantsRepo = Depends(get_tenants_repo),
) -> TenantsService:
    """
    Создаёт и возвращает экземпляр сервиса tenants.

    Аргументы:
        tenants_repo (TenantsRepo): Репозиторий tenants.

    Возвращает:
        TenantsService: Сервис tenants для бизнес-логики.
    """
    return TenantsService(tenants_repo)
