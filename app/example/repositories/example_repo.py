from sqlalchemy.ext.asyncio import AsyncSession


class ExampleRepo:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db
