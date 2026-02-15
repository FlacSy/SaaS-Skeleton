from fastapi import APIRouter, Depends, HTTPException, Query

from app.admin.dependencies import get_admin_service
from app.admin.models.admin_model import (
    TenantCreate,
    TenantResponse,
    TenantUpdate,
    UserCreate,
    UserResponse,
    UserUpdate,
)
from app.admin.services.admin_service import AdminService
from app.auth.core.deps import require_role
from core.schemas import User, UserRole

router = APIRouter(prefix="/admin", tags=["Admin"])


def _user_to_response(u) -> UserResponse:
    return UserResponse(id=u.id, email=u.email, tenant_id=u.tenant_id, role=u.role.value)


# ----- Stats -----
@router.get("/stats")
async def admin_stats(
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Количество tenants и users (только для admin)."""
    tenants_count = await service.admin_repo.count_tenants()
    users_count = await service.admin_repo.count_users()
    return {"tenants": tenants_count, "users": users_count}


# ----- Tenants CRUD -----
@router.get("/tenants", response_model=list[TenantResponse])
async def list_tenants(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Список tenants."""
    tenants = await service.list_tenants(skip=skip, limit=limit)
    return tenants


@router.get("/tenants/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: int,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Tenant по id."""
    tenant = await service.get_tenant(tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant не найден")
    return tenant


@router.post("/tenants", response_model=TenantResponse)
async def create_tenant(
    data: TenantCreate,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Создать tenant."""
    try:
        tenant = await service.create_tenant(name=data.name, slug=data.slug)
        return tenant
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/tenants/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: int,
    data: TenantUpdate,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Обновить tenant."""
    try:
        tenant = await service.update_tenant(tenant_id, name=data.name, slug=data.slug)
        if not tenant:
            raise HTTPException(status_code=404, detail="Tenant не найден")
        return tenant
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/tenants/{tenant_id}")
async def delete_tenant(
    tenant_id: int,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Удалить tenant."""
    ok = await service.delete_tenant(tenant_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Tenant не найден")
    return {"ok": True}


# ----- Users CRUD -----
@router.get("/users", response_model=list[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    tenant_id: int | None = Query(None),
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Список пользователей (опционально по tenant_id)."""
    users = await service.list_users(skip=skip, limit=limit, tenant_id=tenant_id)
    return [_user_to_response(u) for u in users]


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Пользователь по id."""
    user = await service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return _user_to_response(user)


@router.post("/users", response_model=UserResponse)
async def create_user(
    data: UserCreate,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Создать пользователя."""
    try:
        user = await service.create_user(
            email=data.email,
            password=data.password,
            tenant_id=data.tenant_id,
            role=data.role.value,
        )
        return _user_to_response(user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    data: UserUpdate,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Обновить пользователя."""
    try:
        user = await service.update_user(
            user_id,
            email=data.email,
            password=data.password,
            tenant_id=data.tenant_id,
            role=data.role.value if data.role else None,
        )
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        return _user_to_response(user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(require_role(UserRole.ADMIN)),
    service: AdminService = Depends(get_admin_service),
):
    """Удалить пользователя."""
    ok = await service.delete_user(user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return {"ok": True}
