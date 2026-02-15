from app.example.repositories.example_repo import ExampleRepo


class ExampleService:
    def __init__(self, example_repo: ExampleRepo):
        """
        Инициализирует сервис example.

        Аргументы:
            example_repo (ExampleRepo): Репозиторий для работы с example.
        """
        self.example_repo = example_repo
