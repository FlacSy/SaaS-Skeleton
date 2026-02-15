from app.tenants.repositories.tenants_repo import TenantsRepo


class TenantsService:
    def __init__(self, tenants_repo: TenantsRepo):
        """
        Инициализирует сервис tenants.

        Аргументы:
            tenants_repo (TenantsRepo): Репозиторий для работы с tenants.
        """
        self.tenants_repo = tenants_repo
