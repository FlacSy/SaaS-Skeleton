from app.admin.repositories.admin_repo import AdminRepo
from core.schemas import Tenant, User
from core.utils.password import hash_password


class AdminService:
    def __init__(self, admin_repo: AdminRepo):
        self.admin_repo = admin_repo

    # ----- Tenants -----
    async def list_tenants(self, skip: int = 0, limit: int = 100) -> list[Tenant]:
        return await self.admin_repo.get_tenants(skip=skip, limit=limit)

    async def get_tenant(self, tenant_id: int) -> Tenant | None:
        return await self.admin_repo.get_tenant_by_id(tenant_id)

    async def create_tenant(self, name: str, slug: str) -> Tenant:
        if await self.admin_repo.get_tenant_by_slug(slug):
            raise ValueError(f"Tenant с slug '{slug}' уже существует")
        return await self.admin_repo.create_tenant(name=name, slug=slug)

    async def update_tenant(
        self, tenant_id: int, name: str | None = None, slug: str | None = None
    ) -> Tenant | None:
        tenant = await self.admin_repo.get_tenant_by_id(tenant_id)
        if not tenant:
            return None
        if slug:
            existing = await self.admin_repo.get_tenant_by_slug(slug)
            if existing and existing.id != tenant_id:
                raise ValueError(f"Tenant с slug '{slug}' уже существует")
        return await self.admin_repo.update_tenant(tenant, name=name, slug=slug)

    async def delete_tenant(self, tenant_id: int) -> bool:
        tenant = await self.admin_repo.get_tenant_by_id(tenant_id)
        if not tenant:
            return False
        await self.admin_repo.delete_tenant(tenant)
        return True

    # ----- Users -----
    async def list_users(
        self, skip: int = 0, limit: int = 100, tenant_id: int | None = None
    ) -> list[User]:
        return await self.admin_repo.get_users(skip=skip, limit=limit, tenant_id=tenant_id)

    async def get_user(self, user_id: int) -> User | None:
        return await self.admin_repo.get_user_by_id(user_id)

    async def create_user(
        self, email: str, password: str, tenant_id: int, role: str = "user"
    ) -> User:
        if await self.admin_repo.get_user_by_email(email):
            raise ValueError(f"Пользователь с email '{email}' уже существует")
        tenant = await self.admin_repo.get_tenant_by_id(tenant_id)
        if not tenant:
            raise ValueError(f"Tenant с id {tenant_id} не найден")
        hashed = hash_password(password)
        return await self.admin_repo.create_user(
            email=email, hashed_password=hashed, tenant_id=tenant_id, role=role
        )

    async def update_user(
        self,
        user_id: int,
        email: str | None = None,
        password: str | None = None,
        tenant_id: int | None = None,
        role: str | None = None,
    ) -> User | None:
        user = await self.admin_repo.get_user_by_id(user_id)
        if not user:
            return None
        if email:
            existing = await self.admin_repo.get_user_by_email(email)
            if existing and existing.id != user_id:
                raise ValueError(f"Пользователь с email '{email}' уже существует")
        if tenant_id and not await self.admin_repo.get_tenant_by_id(tenant_id):
            raise ValueError(f"Tenant с id {tenant_id} не найден")
        hashed = hash_password(password) if password else None
        return await self.admin_repo.update_user(
            user,
            email=email,
            hashed_password=hashed,
            tenant_id=tenant_id,
            role=role,
        )

    async def delete_user(self, user_id: int) -> bool:
        user = await self.admin_repo.get_user_by_id(user_id)
        if not user:
            return False
        await self.admin_repo.delete_user(user)
        return True
