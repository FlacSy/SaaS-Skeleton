from dotenv import load_dotenv

load_dotenv()

import os
from functools import lru_cache
from typing import List, Literal

import yaml
from pydantic import BaseModel


class AppConfig(BaseModel):
    title: str = "Service Template"
    version: str = "0.0.0"


class UvicornConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4


class CORSConfig(BaseModel):
    allow_origins: List[str] = ["*"]
    allow_credentials: bool = True
    allow_methods: List[str] = ["*"]
    allow_headers: List[str] = ["*"]
    expose_headers: List[str] = ["*"]


class LoggingConfig(BaseModel):
    level: int = 20
    format: str = "%(asctime)s - %(levelname)s - %(message)s"
    logs_dir: str = "./logs"
    dev_mode: bool = False
    log_to_console: bool = True
    ignore_endpoints: List[str] = [
        "/api/docs",
        "/api/redoc",
        "/api/openapi.json",
        "/api/v1/monitoring/health",
        "/api/v1/monitoring/ready",
        "/api/v1/monitoring/metrics",
    ]


class DatabaseConfig(BaseModel):
    connect_string: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/demo_saas",
    )


class AuthConfig(BaseModel):
    jwt_secret: str = os.getenv("JWT_SECRET", "dev-secret-change-in-production-min-32-chars!")
    jwt_algorithm: str = "HS256"
    access_expire_minutes: int = 30
    refresh_expire_days: int = 7

    def is_production_secret(self) -> bool:
        """Проверяет, что JWT секрет не dev-default в production."""
        return self.jwt_secret != "dev-secret-change-in-production-min-32-chars!"


class SecurityHeadersConfig(BaseModel):
    """Безопасные HTTP заголовки."""

    hsts_max_age: int = 31536000  # 1 год
    hsts_include_subdomains: bool = True
    x_frame_options: str = "DENY"
    x_content_type_options: str = "nosniff"
    referrer_policy: str = "strict-origin-when-cross-origin"
    content_security_policy: str = "default-src 'self'; frame-ancestors 'none'"


class BillingConfig(BaseModel):
    stripe_secret_key: str | None = os.getenv("STRIPE_SECRET_KEY")
    stripe_price_pro: str = os.getenv(
        "STRIPE_PRICE_PRO", "price_mock_pro"
    )  # price_xxx из Stripe Dashboard


class Config(BaseModel):
    app: AppConfig = AppConfig()
    uvicorn: UvicornConfig = UvicornConfig()
    cors: CORSConfig = CORSConfig()
    logging: LoggingConfig = LoggingConfig()
    database: DatabaseConfig = DatabaseConfig()
    auth: AuthConfig = AuthConfig()
    billing: BillingConfig = BillingConfig()
    security_headers: SecurityHeadersConfig = SecurityHeadersConfig()


class LoadConfig:
    def load_config(self, config_path: str = "./config.yaml") -> Config:
        """
        Загружает конфигурацию из YAML файла.

        Аргументы:
            config_path (str, optional): Путь к файлу конфигурации YAML. По умолчанию "./config.yaml".

        Возвращает:
            Config: Объект конфигурации, заполненный из файла.
        """
        with open(config_path, "r") as file:
            yaml_config = yaml.safe_load(file) or {}

        # Env overrides for Docker/deploy
        if db_url := os.getenv("DATABASE_URL"):
            yaml_config.setdefault("database", {})["connect_string"] = db_url
        if jwt_secret := os.getenv("JWT_SECRET"):
            yaml_config.setdefault("auth", {})["jwt_secret"] = jwt_secret
        if cors_origins := os.getenv("CORS_ALLOW_ORIGINS"):
            yaml_config.setdefault("cors", {})["allow_origins"] = [
                o.strip() for o in cors_origins.split(",")
            ]

        return Config(**yaml_config)

    @lru_cache
    def get_config(self) -> Config:
        """
        Возвращает кешированную конфигурацию приложения.

        Если переменная окружения CONFIG_PATH установлена,
        загружает конфигурацию из указанного файла, иначе — из "config.yaml".

        Возвращает:
            Config: Объект конфигурации приложения.
        """
        config_path = os.getenv("CONFIG_PATH")
        if config_path:
            return self.load_config(config_path)
        else:
            return self.load_config("config.yaml")
