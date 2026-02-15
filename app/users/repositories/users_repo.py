from sqlalchemy.ext.asyncio import AsyncSession


class UsersRepo:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db
