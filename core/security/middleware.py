"""Security headers middleware."""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from core.config import config

# Пути, где нужна мягкая CSP (Swagger UI, ReDoc грузят скрипты с CDN)
DOCS_PATHS = {"/api/docs", "/api/redoc"}

# CSP для /api/docs и /api/redoc (разрешены CDN Swagger/ReDoc)
CSP_DOCS = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; "
    "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net; "
    "img-src 'self' data: https:; "
    "frame-ancestors 'none'"
)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Добавляет безопасные HTTP заголовки (CSP, HSTS, X-Frame-Options и др.)."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        path = request.url.path

        sh = config.security_headers

        # HSTS — принудительное HTTPS (только если уже HTTPS)
        hsts_parts = [f"max-age={sh.hsts_max_age}"]
        if sh.hsts_include_subdomains:
            hsts_parts.append("includeSubDomains")
        response.headers["Strict-Transport-Security"] = "; ".join(hsts_parts)

        response.headers["X-Frame-Options"] = sh.x_frame_options
        response.headers["X-Content-Type-Options"] = sh.x_content_type_options
        response.headers["Referrer-Policy"] = sh.referrer_policy

        # CSP: для Swagger/ReDoc — мягкая (CDN), для остального — строгая
        csp = CSP_DOCS if path in DOCS_PATHS else sh.content_security_policy
        response.headers["Content-Security-Policy"] = csp

        return response
