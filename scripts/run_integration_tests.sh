#!/usr/bin/env bash
# Запуск интеграционных тестов (с реальной PostgreSQL).
# Вариант 1 (локально): создайте БД demo_saas_test и запустите PostgreSQL.
# Вариант 2 (Docker): docker-compose up -d postgres redis, затем:
#   docker-compose exec app bash -c "apt-get update && apt-get install -y postgresql-client && createdb -h postgres -U postgres demo_saas_test 2>/dev/null || true"
#   TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@postgres:5432/demo_saas_test pytest tests/integration -v

set -e
export TESTING=1
export TEST_DATABASE_URL="${TEST_DATABASE_URL:-postgresql+asyncpg://postgres:postgres@localhost:5432/demo_saas_test}"

echo "Running integration + unit tests (DB: $TEST_DATABASE_URL)"
python -m pytest tests/ app/auth/tests app/billing/tests app/monitoring/tests -v "$@"
