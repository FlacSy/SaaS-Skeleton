from fastapi import APIRouter, Depends, HTTPException

from app.auth.core.deps import get_current_user
from app.auth.dependencies import get_auth_service
from app.auth.models.auth_model import LoginRequest, RefreshRequest, TokenResponse
from app.auth.models.user_model import UserResponse, user_to_response
from app.auth.services.auth_service import AuthService
from core.schemas.user_schema import User

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """Вход по email и паролю. Возвращает access и refresh токены."""
    result = await auth_service.login(data.email, data.password)
    if not result:
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    return TokenResponse(**result)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    data: RefreshRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """Обновление access токена по refresh токену."""
    result = await auth_service.refresh_tokens(data.refresh_token)
    if not result:
        raise HTTPException(status_code=401, detail="Невалидный или истёкший refresh токен")
    return TokenResponse(**result)


@router.get("/me", response_model=UserResponse)
async def me(user: User = Depends(get_current_user)):
    """Текущий пользователь (требует Bearer токен)."""
    return user_to_response(user)
