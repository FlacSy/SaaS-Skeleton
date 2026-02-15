from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.users.repositories.users_repo import UsersRepo
from app.users.services.users_service import UsersService
from core.database import get_db


def get_users_repo(db: AsyncSession = Depends(get_db)) -> UsersRepo:
    """
    Создаёт и возвращает экземпляр репозитория users.

    Аргументы:
        db (AsyncSession): Асинхронная сессия базы данных.

    Возвращает:
        UsersRepo: Репозиторий users с доступом к базе данных.
    """
    return UsersRepo(db)


def get_users_service(
    users_repo: UsersRepo = Depends(get_users_repo),
) -> UsersService:
    """
    Создаёт и возвращает экземпляр сервиса users.

    Аргументы:
        users_repo (UsersRepo): Репозиторий users.

    Возвращает:
        UsersService: Сервис users для бизнес-логики.
    """
    return UsersService(users_repo)
