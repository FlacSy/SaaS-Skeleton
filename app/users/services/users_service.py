from app.users.repositories.users_repo import UsersRepo


class UsersService:
    def __init__(self, users_repo: UsersRepo):
        """
        Инициализирует сервис users.

        Аргументы:
            users_repo (UsersRepo): Репозиторий для работы с users.
        """
        self.users_repo = users_repo
