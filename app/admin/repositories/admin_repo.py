from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.schemas import Tenant, User


class AdminRepo:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    # ----- Tenants -----
    async def get_tenants(self, skip: int = 0, limit: int = 100) -> list[Tenant]:
        result = await self.db.execute(select(Tenant).offset(skip).limit(limit).order_by(Tenant.id))
        return list(result.scalars().all())

    async def get_tenant_by_id(self, tenant_id: int) -> Tenant | None:
        result = await self.db.execute(select(Tenant).where(Tenant.id == tenant_id))
        return result.scalar_one_or_none()

    async def get_tenant_by_slug(self, slug: str) -> Tenant | None:
        result = await self.db.execute(select(Tenant).where(Tenant.slug == slug))
        return result.scalar_one_or_none()

    async def create_tenant(self, name: str, slug: str) -> Tenant:
        tenant = Tenant(name=name, slug=slug)
        self.db.add(tenant)
        await self.db.commit()
        await self.db.refresh(tenant)
        return tenant

    async def update_tenant(
        self, tenant: Tenant, name: str | None = None, slug: str | None = None
    ) -> Tenant:
        if name is not None:
            tenant.name = name
        if slug is not None:
            tenant.slug = slug
        await self.db.commit()
        await self.db.refresh(tenant)
        return tenant

    async def delete_tenant(self, tenant: Tenant) -> None:
        await self.db.delete(tenant)
        await self.db.commit()

    # ----- Users -----
    async def get_users(
        self, skip: int = 0, limit: int = 100, tenant_id: int | None = None
    ) -> list[User]:
        q = select(User)
        if tenant_id is not None:
            q = q.where(User.tenant_id == tenant_id)
        result = await self.db.execute(q.offset(skip).limit(limit).order_by(User.id))
        return list(result.scalars().all())

    async def get_user_by_id(self, user_id: int) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create_user(
        self, email: str, hashed_password: str, tenant_id: int, role: str
    ) -> User:
        from core.schemas.user_schema import UserRole

        user = User(
            email=email,
            hashed_password=hashed_password,
            tenant_id=tenant_id,
            role=UserRole(role),
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def update_user(
        self,
        user: User,
        email: str | None = None,
        hashed_password: str | None = None,
        tenant_id: int | None = None,
        role: str | None = None,
    ) -> User:
        from core.schemas.user_schema import UserRole

        if email is not None:
            user.email = email
        if hashed_password is not None:
            user.hashed_password = hashed_password
        if tenant_id is not None:
            user.tenant_id = tenant_id
        if role is not None:
            user.role = UserRole(role)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def delete_user(self, user: User) -> None:
        await self.db.delete(user)
        await self.db.commit()

    async def count_tenants(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(Tenant))
        return result.scalar() or 0

    async def count_users(self, tenant_id: int | None = None) -> int:
        q = select(func.count()).select_from(User)
        if tenant_id is not None:
            q = q.where(User.tenant_id == tenant_id)
        result = await self.db.execute(q)
        return result.scalar() or 0
