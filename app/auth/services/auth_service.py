import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app.auth.repositories.auth_repo import AuthRepo
from core.config import config
from core.utils.password import verify_password


class AuthService:
    def __init__(self, auth_repo: AuthRepo):
        self.auth_repo = auth_repo
        self._auth_config = config.auth

    def _verify_password(self, plain: str, hashed: str) -> bool:
        return verify_password(plain, hashed)

    def _create_access_token(self, user_id: int, tenant_id: int, role: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=self._auth_config.access_expire_minutes
        )
        payload = {
            "sub": str(user_id),  # PyJWT требует sub как str
            "tenant_id": tenant_id,
            "role": role,
            "exp": expire,
            "type": "access",
        }
        return jwt.encode(
            payload,
            self._auth_config.jwt_secret,
            algorithm=self._auth_config.jwt_algorithm,
        )

    def _create_refresh_token(self, user_id: int) -> str:
        return secrets.token_urlsafe(32)

    def _hash_refresh_token(self, token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    async def login(self, email: str, password: str) -> dict | None:
        user = await self.auth_repo.get_user_by_email(email)
        if not user or not self._verify_password(password, user.hashed_password):
            return None
        access_token = self._create_access_token(user.id, user.tenant_id, user.role.value)
        refresh_token = self._create_refresh_token(user.id)
        refresh_hash = self._hash_refresh_token(refresh_token)
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=self._auth_config.refresh_expire_days
        )
        await self.auth_repo.create_refresh_token(user.id, refresh_hash, expires_at)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    async def refresh_tokens(self, refresh_token: str) -> dict | None:
        token_hash = self._hash_refresh_token(refresh_token)
        rt = await self.auth_repo.get_refresh_token(token_hash)
        if not rt:
            return None
        user = await self.auth_repo.get_user_by_id(rt.user_id)
        if not user:
            return None
        await self.auth_repo.delete_refresh_token(token_hash)
        access_token = self._create_access_token(user.id, user.tenant_id, user.role.value)
        new_refresh = self._create_refresh_token(user.id)
        new_hash = self._hash_refresh_token(new_refresh)
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=self._auth_config.refresh_expire_days
        )
        await self.auth_repo.create_refresh_token(user.id, new_hash, expires_at)
        return {
            "access_token": access_token,
            "refresh_token": new_refresh,
            "token_type": "bearer",
        }

    async def get_user_by_id(self, user_id: int):
        return await self.auth_repo.get_user_by_id(user_id)
