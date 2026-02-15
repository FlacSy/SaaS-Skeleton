from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.admin.repositories.admin_repo import AdminRepo
from app.admin.services.admin_service import AdminService
from core.database import get_db


def get_admin_repo(db: AsyncSession = Depends(get_db)) -> AdminRepo:
    """
    Создаёт и возвращает экземпляр репозитория admin.

    Аргументы:
        db (AsyncSession): Асинхронная сессия базы данных.

    Возвращает:
        AdminRepo: Репозиторий admin с доступом к базе данных.
    """
    return AdminRepo(db)


def get_admin_service(
    admin_repo: AdminRepo = Depends(get_admin_repo),
) -> AdminService:
    """
    Создаёт и возвращает экземпляр сервиса admin.

    Аргументы:
        admin_repo (AdminRepo): Репозиторий admin.

    Возвращает:
        AdminService: Сервис admin для бизнес-логики.
    """
    return AdminService(admin_repo)
