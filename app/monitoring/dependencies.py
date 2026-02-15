from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.monitoring.repositories.monitoring_repo import MonitoringRepo
from app.monitoring.services.monitoring_service import MonitoringService
from core.database import get_db


def get_monitoring_repo(db: AsyncSession = Depends(get_db)) -> MonitoringRepo:
    """
    Создаёт и возвращает экземпляр репозитория monitoring.

    Аргументы:
        db (AsyncSession): Асинхронная сессия базы данных.

    Возвращает:
        MonitoringRepo: Репозиторий monitoring с доступом к базе данных.
    """
    return MonitoringRepo(db)


def get_monitoring_service(
    monitoring_repo: MonitoringRepo = Depends(get_monitoring_repo),
) -> MonitoringService:
    """
    Создаёт и возвращает экземпляр сервиса monitoring.

    Аргументы:
        monitoring_repo (MonitoringRepo): Репозиторий monitoring.

    Возвращает:
        MonitoringService: Сервис monitoring для бизнес-логики.
    """
    return MonitoringService(monitoring_repo)
