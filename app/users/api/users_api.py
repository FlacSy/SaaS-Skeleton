from fastapi import APIRouter, Depends

from app.auth.core.deps import get_current_user, get_tenant_id
from core.schemas import User

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me")
async def me(user: User = Depends(get_current_user)):
    """Текущий пользователь (дублирует /auth/me для удобства)."""
    return {
        "id": user.id,
        "email": user.email,
        "tenant_id": user.tenant_id,
        "role": user.role.value,
    }
