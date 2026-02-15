#!/usr/bin/env python3
"""Скрипт создания тестового tenant и user для dev."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select
from core.database.db import async_session_maker, init_db

# Регистрация моделей
from core.schemas import Tenant, User, RefreshToken
from core.utils.password import hash_password
from app.auth.repositories.auth_repo import AuthRepo


async def main():
    await init_db()
    async with async_session_maker() as db:
        repo = AuthRepo(db)
        result = await db.execute(select(User).where(User.email == "admin@example.com"))
        if result.scalar_one_or_none():
            print("User admin@example.com already exists")
            return
        tenant_result = await db.execute(select(Tenant).where(Tenant.slug == "demo"))
        tenant = tenant_result.scalar_one_or_none()
        if not tenant:
            tenant = await repo.create_tenant("Demo Tenant", "demo")
        hashed = hash_password("admin123")
        await repo.create_user("admin@example.com", hashed, tenant.id, "admin")
        print("Created: tenant=Demo, user=admin@example.com / admin123")


if __name__ == "__main__":
    asyncio.run(main())
