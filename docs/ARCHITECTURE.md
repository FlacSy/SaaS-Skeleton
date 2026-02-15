# Техническая документация: Architecture & Tools

**Проект:** SaaS Skeleton  
**Версия:** 0.1.0  
**Стек:** FastAPI, SQLAlchemy 2 (async), PostgreSQL, Redis, Stripe

---

## 1. Архитектура приложения

### 1.1 Общая схема

![GeneralDiagram](./GeneralDiagram.jpg)


### 1.2 Слои и ответственность

| **Слой** | **Путь** | **Задача** |
|----------|----------|------------|
| **API** | `app/<module>/api/` | Принимает запросы, валидирует Pydantic-модели, вызывает сервисы, формирует ответы |
| **Services** | `app/<module>/services/` | Бизнес-логика: аутентификация, авторизация, создание подписок, расчёты |
| **Repositories** | `app/<module>/repositories/` | Работа с БД: CRUD, выборки, связь моделей |
| **Models (Pydantic)** | `app/<module>/models/` | Схемы запросов/ответов API |
| **Schemas (SQLAlchemy)** | `core/schemas/` | ORM-модели таблиц БД |

### 1.3 Auth: deps и ограничение по tenant

- **`app/auth/core/deps.py`** — `get_current_user`, `get_tenant_id`, `require_role(UserRole.ADMIN)`
- JWT payload: `sub` (user_id), `tenant_id`, `role`, `type` (access/refresh)
- Эндпоинты с ограничением по tenant используют `get_tenant_id` → данные только своего tenant

### 1.4 Поток запроса (пример: логин)

1. `POST /api/v1/auth/login` → `auth_router`
2. Валидация body через Pydantic (`LoginRequest`)
3. `AuthService.login()` — проверка пароля (bcrypt), создание токенов
4. `AuthRepo` — поиск пользователя, сохранение refresh-токена
5. Ответ: `{access_token, refresh_token, token_type, expires_in}`

---

## 2. База данных

### 2.1 Технологии

| **Компонент** | **Описание** |
|---------------|--------------|
| **СУБД** | PostgreSQL 16+ |
| **Драйвер** | asyncpg (асинхронный) |
| **ORM** | SQLAlchemy 2.x (async) |
| **Миграции** | `Base.metadata.create_all` (dev). Для production — рекомендованы Alembic |

### 2.2 Подключение

- **URL:** `postgresql+asyncpg://user:pass@host:port/dbname`
- **Конфиг:** `config.database.connect_string` или `DATABASE_URL`
- **Сессии:** `async_session_maker` (из `core.database.db`)

```python
from core.database.db import async_session_maker

async with async_session_maker() as session:
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
```

### 2.3 Схема данных (ER)

![ER](./ER.jpg)

### 2.4 Таблицы и поля

| **Таблица** | **Описание** |
|-------------|---------------|
| **tenants** | Организации. `slug` — уникальный идентификатор |
| **users** | Пользователи. `tenant_id` — мультитенантность, `role` — admin/user |
| **refresh_tokens** | Хеши refresh-токенов. Ротация при использовании |
| **subscriptions** | Подписки tenant. Одна подписка на tenant, `ON DELETE CASCADE` |

### 2.5 Multi-tenant изоляция

- Все данные привязаны к `tenant_id`
- JWT payload содержит `tenant_id`, `user_id`, `role`
- Эндпоинты используют `get_tenant_id` — данные только своего tenant
- Admin работает с любым tenant через `/admin`

---

## 3. Инструменты и инфраструктура

### 3.1 Конфигурация

| **Источник** | **Приоритет** | **Описание** |
|--------------|---------------|--------------|
| `config.yaml` | Базовый | YAML с настройками app, CORS, logging |
| Переменные окружения | Выше | `DATABASE_URL`, `JWT_SECRET`, `REDIS_URL`, `STRIPE_*` |
| `CONFIG_PATH` | Опционально | Альтернативный путь к YAML |

**Структура `Config` (Pydantic):**

- `AppConfig` — title, version
- `UvicornConfig` — host, port, workers
- `CORSConfig` — origins, credentials, methods, headers
- `DatabaseConfig` — connect_string
- `AuthConfig` — jwt_secret, algorithm, expires
- `BillingConfig` — stripe_secret_key, stripe_price_pro
- `SecurityHeadersConfig` (в `config.security_headers`) — HSTS, CSP, X-Frame-Options
- `LoggingConfig` — level, format, logs_dir, ignore_endpoints

### 3.2 Логирование

- **Библиотека:** lynx-logger (поверх structlog)
- **Конфиг:** `core/logging/__init__.py` — `LogConfig` из `config.logging`
- **Middleware:** FastAPILoggingMiddleware — логирование запросов (отключено при `TESTING=1`)
- **Санитизация:** `core.utils.sanitize.sanitize_for_logging()` — маскировка чувствительных данных

### 3.3 Redis

- **Назначение:** сессии, кеш, rate limiting (заготовка)
- **Клиент:** `AsyncRedisClient` (singleton), `Redis.from_url`
- **Переменная:** `REDIS_URL` (default: `redis://localhost:6379/0`)
- **Lifespan:** ping при старте, `close()` при остановке (пропускается при `TESTING=1`)

### 3.4 Безопасность

| **Механизм** | **Реализация** |
|--------------|----------------|
| **Пароли** | bcrypt (`core.utils.password`) |
| **JWT** | HS256, access 30 мин, refresh 7 дней |
| **Refresh tokens** | Хранятся как SHA-256 хеш, ротация при использовании |
| **Security headers** | HSTS, X-Frame-Options, CSP, X-Content-Type-Options, Referrer-Policy |
| **Production** | `AuthConfig.is_production_secret()` — проверка JWT_SECRET при старте |

### 3.5 Мониторинг

| **Эндпоинт** | **Назначение** |
|--------------|----------------|
| `/health` | Liveness probe (всегда 200) |
| `/ready` | Readiness probe (БД, Redis). 503 при недоступности |
| `/metrics` | Prometheus: `http_requests_total`, `http_request_duration_seconds`, `http_errors_total` |

**PrometheusMiddleware:** исключает `/health`, `/ready`, `/metrics`, `/api/docs`, `/api/redoc`, `/favicon.ico` (отключён при `TESTING=1`).

---

## 4. Billing (платежи)

### 4.1 Провайдеры (`app/billing/providers/`)

| **Провайдер** | **Условие** | **Описание** |
|---------------|------------|--------------|
| **MockPaymentProvider** | `STRIPE_SECRET_KEY` не задан | Эмуляция без Stripe API |
| **StripePaymentProvider** | `STRIPE_SECRET_KEY` задан (sk_*) | Реальные платежи Stripe (sandbox: sk_test_*) |

### 4.2 Планы и статусы

- **Планы:** `free`, `trial`, `pro`, `enterprise`
- **Статусы подписки:** `active`, `trialing`, `canceled`, `past_due`

### 4.3 Эндпоинты

| **Метод** | **Путь** | **Описание** |
|-----------|----------|--------------|
| GET | `/api/v1/billing/subscription` | Текущая подписка tenant |
| POST | `/api/v1/billing/subscription` | Оформить подписку (plan: pro) |
| GET | `/api/v1/billing/trial` | Статус trial |
| POST | `/api/v1/billing/trial/start` | Начать trial на 14 дней |

---

## 5. Запуск и окружения

| **Окружение** | **Действия** |
|---------------|--------------|
| **Development** | `uvicorn main:app --reload` |
| **Docker** | `docker compose up`, порты 8000, 5433, 6380, healthcheck на `/health` |
| **Testing** | `TESTING=1`, БД `demo_saas_test`, без Redis init, без Prometheus/Logging middleware |
| **Production** | `JWT_SECRET` обязателен, gunicorn+uvicorn, проверка `is_production_secret()` |

---

## 6. Структура файлов

```
demo-saas/
├── main.py                    # Точка входа, lifespan, роутеры, middleware
├── config.yaml                # Конфигурация (если используется)
├── conftest.py                # Pytest фикстуры (тестовая БД, client, seed)
├── app/
│   ├── auth/                  # Логин, refresh, JWT
│   │   ├── api/
│   │   ├── core/deps.py       # get_current_user, get_tenant_id, require_role
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── models/            # Pydantic: LoginRequest, TokenResponse, UserResponse
│   │   └── dependencies.py
│   ├── admin/                 # CRUD tenants/users (admin only)
│   │   ├── api/
│   │   ├── models/            # Pydantic: TenantCreate, UserCreate, ...
│   │   ├── services/
│   │   └── repositories/
│   ├── billing/               # Подписки, trial, Stripe/Mock
│   │   ├── api/
│   │   ├── providers/         # base, mock_provider, stripe_provider
│   │   ├── models/            # Pydantic: SubscriptionResponse, TrialStatusResponse
│   │   ├── services/
│   │   └── repositories/
│   ├── users/                 # /users/me
│   ├── tenants/               # (резерв)
│   ├── monitoring/            # Health, metrics
│   │   ├── api/
│   │   ├── health.py          # check_database, check_redis
│   │   ├── metrics.py         # Prometheus counters, histogram
│   │   └── middleware.py      # PrometheusMiddleware
│   └── example/               # Пример роута
├── core/
│   ├── config/                # Загрузка config + env
│   ├── database/              # engine, async_session_maker, init_db
│   ├── schemas/               # SQLAlchemy: Tenant, User, UserRole, RefreshToken, Subscription
│   ├── redis/                 # AsyncRedisClient
│   ├── security/              # SecurityHeadersMiddleware
│   ├── logging/               # lynx-logger
│   └── utils/                 # password, sanitize
├── scripts/
│   ├── seed_dev.py            # demo tenant + admin user
│   └── run_integration_tests.sh
├── tests/
│   ├── integration/           # Интеграционные тесты (auth, admin, billing, monitoring)
│   └── unit/                  # Unit-тесты (access_control, security)
└── docs/
```

---

## 7. Тесты

| **Тип** | **Путь** | **Запуск** |
|---------|----------|------------|
| **Unit (моки)** | `tests/unit/`, `app/auth/tests/`, `app/billing/tests/`, `app/monitoring/tests/` | `TESTING=1 pytest tests/unit app/auth/tests app/billing/tests app/monitoring/tests -v` |
| **Интеграционные** | `tests/integration/` | `createdb demo_saas_test && TESTING=1 pytest tests/integration -v` |
| **Все** | — | `TESTING=1 pytest tests/ app/auth/tests app/billing/tests app/monitoring/tests -v` |

**Фикстуры (conftest.py):** `db_session`, `client`, `seed_tenant`, `seed_admin`, `seed_user`, `auth_headers`, `user_auth_headers`, `test_async_session_fixture`.
