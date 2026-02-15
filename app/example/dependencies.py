from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.example.repositories.example_repo import ExampleRepo
from app.example.services.example_service import ExampleService
from core.database import get_db


def get_example_repo(db: AsyncSession = Depends(get_db)) -> ExampleRepo:
    """
    Создаёт и возвращает экземпляр репозитория example.

    Аргументы:
        db (AsyncSession): Асинхронная сессия базы данных.

    Возвращает:
        ExampleRepo: Репозиторий example с доступом к базе данных.
    """
    return ExampleRepo(db)


def get_example_service(
    example_repo: ExampleRepo = Depends(get_example_repo),
) -> ExampleService:
    """
    Создаёт и возвращает экземпляр сервиса example.

    Аргументы:
        example_repo (ExampleRepo): Репозиторий example.

    Возвращает:
        ExampleService: Сервис example для бизнес-логики.
    """
    return ExampleService(example_repo)
