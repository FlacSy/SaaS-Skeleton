#!/usr/bin/env python3
"""
Демо-данные для публичного тестирования.
Полностью сбрасывает БД и заполняет фиксированным набором:
- 2 tenant'а (Demo, Acme Corp)
- 4 пользователя (admin, user с trial, user с pro, user free)
- Подписки в разных состояниях

Запуск: python scripts/seed_demo.py
Для сброса к «чистому» демо-состоянию — просто запустите снова (идемпотентно).
"""
import asyncio
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text
from core.database.db import async_session_maker, init_db
from core.utils.password import hash_password
from app.auth.repositories.auth_repo import AuthRepo
from app.billing.repositories.billing_repo import BillingRepo
from core.schemas.subscription_schema import Plan, SubscriptionStatus


# Порядок таблиц для TRUNCATE (дочерние перед родительскими)
TABLES = ["refresh_tokens", "subscriptions", "users", "tenants"]


async def truncate_all(db):
    """Очистить все демо-таблицы."""
    for table in TABLES:
        await db.execute(text(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE"))


async def run_seed_demo():
    """Сброс БД и заполнение демо-данными. Можно вызывать из приложения."""
    async with async_session_maker() as db:
        await truncate_all(db)
        await db.commit()

        auth_repo = AuthRepo(db)
        billing_repo = BillingRepo(db)

        # Tenant 1: Demo
        t1 = await auth_repo.create_tenant("Demo Tenant", "demo")
        # Tenant 2: Acme
        t2 = await auth_repo.create_tenant("Acme Corp", "acme")

        pw_admin = hash_password("admin123")
        pw_user = hash_password("user123")

        # admin@example.com — admin
        await auth_repo.create_user("admin@example.com", pw_admin, t1.id, "admin")

        # user@example.com — обычный user, tenant Demo
        u2 = await auth_repo.create_user("user@example.com", pw_user, t1.id, "user")

        # alice@acme.com — user в Acme, с trial
        u3 = await auth_repo.create_user("alice@acme.com", pw_user, t2.id, "user")

        # bob@acme.com — user в Acme, с pro
        u4 = await auth_repo.create_user("bob@acme.com", pw_user, t2.id, "user")

        # Подписка Demo — free
        await billing_repo.create_subscription(
            t1.id, Plan.FREE.value, SubscriptionStatus.ACTIVE.value
        )

        # Подписка Acme — trial для alice
        trial_end = datetime.now(timezone.utc) + timedelta(days=7)
        await billing_repo.create_subscription(
            t2.id,
            Plan.TRIAL.value,
            SubscriptionStatus.TRIALING.value,
            trial_ends_at=trial_end,
            current_period_end=trial_end,
        )

        # Для демо разнообразия: создаём pro-подписку поверх trial через update
        # (в реальности это делается через billing API; для seed просто создадим второй tenant)
        t3 = await auth_repo.create_tenant("Pro Showcase", "pro-showcase")
        u5 = await auth_repo.create_user("pro@example.com", pw_user, t3.id, "user")
        period_end = datetime.now(timezone.utc) + timedelta(days=30)
        await billing_repo.create_subscription(
            t3.id,
            Plan.PRO.value,
            SubscriptionStatus.ACTIVE.value,
            stripe_customer_id="cus_demo",
            stripe_subscription_id="sub_demo",
            current_period_end=period_end,
        )


def _print_accounts():
    print("Demo data loaded. Accounts:")
    print("  admin@example.com / admin123  (admin, Demo)")
    print("  user@example.com / user123   (user, Demo, free)")
    print("  alice@acme.com / user123     (user, Acme, trial)")
    print("  bob@acme.com / user123       (user, Acme, trial)")
    print("  pro@example.com / user123    (user, Pro Showcase, pro)")


async def main():
    await init_db()
    await run_seed_demo()
    _print_accounts()


if __name__ == "__main__":
    asyncio.run(main())
