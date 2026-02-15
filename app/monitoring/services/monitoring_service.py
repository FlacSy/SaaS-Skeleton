from app.monitoring.repositories.monitoring_repo import MonitoringRepo


class MonitoringService:
    def __init__(self, monitoring_repo: MonitoringRepo):
        """
        Инициализирует сервис monitoring.

        Аргументы:
            monitoring_repo (MonitoringRepo): Репозиторий для работы с monitoring.
        """
        self.monitoring_repo = monitoring_repo
