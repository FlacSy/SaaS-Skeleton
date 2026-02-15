from sqlalchemy.ext.asyncio import AsyncSession


class TenantsRepo:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db
