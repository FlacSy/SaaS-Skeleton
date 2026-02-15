from pydantic import BaseModel

from core.schemas.user_schema import UserRole


class UserResponse(BaseModel):
    id: int
    email: str
    tenant_id: int
    role: str

    model_config = {"from_attributes": True}


def user_to_response(user) -> UserResponse:
    return UserResponse(
        id=user.id, email=user.email, tenant_id=user.tenant_id, role=user.role.value
    )
