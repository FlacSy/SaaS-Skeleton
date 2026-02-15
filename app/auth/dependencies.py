from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repositories.auth_repo import AuthRepo
from app.auth.services.auth_service import AuthService
from core.database import get_db


def get_auth_repo(db: AsyncSession = Depends(get_db)) -> AuthRepo:
    """
    Создаёт и возвращает экземпляр репозитория auth.

    Аргументы:
        db (AsyncSession): Асинхронная сессия базы данных.

    Возвращает:
        AuthRepo: Репозиторий auth с доступом к базе данных.
    """
    return AuthRepo(db)


def get_auth_service(
    auth_repo: AuthRepo = Depends(get_auth_repo),
) -> AuthService:
    """
    Создаёт и возвращает экземпляр сервиса auth.

    Аргументы:
        auth_repo (AuthRepo): Репозиторий auth.

    Возвращает:
        AuthService: Сервис auth для бизнес-логики.
    """
    return AuthService(auth_repo)
