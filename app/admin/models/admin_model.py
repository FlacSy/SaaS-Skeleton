from pydantic import BaseModel, EmailStr

from core.schemas.user_schema import UserRole


# ----- Tenant -----
class TenantCreate(BaseModel):
    name: str
    slug: str


class TenantUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None


class TenantResponse(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {"from_attributes": True}


# ----- User -----
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    tenant_id: int
    role: UserRole = UserRole.USER


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    password: str | None = None
    tenant_id: int | None = None
    role: UserRole | None = None


class UserResponse(BaseModel):
    id: int
    email: str
    tenant_id: int
    role: str

    model_config = {"from_attributes": True}
