"""Санитизация данных для безопасного логирования."""

import re


def sanitize_for_logging(msg: str, max_len: int = 500) -> str:
    """Удаляет из сообщений чувствительные данные (пароли, connection strings, токены)."""
    if not msg:
        return msg
    msg = re.sub(r"postgresql[^'\s]*", "postgresql://***", msg, flags=re.IGNORECASE)
    msg = re.sub(r"password['\"]?\s*[:=]\s*[^\s,}\]]+", "password=***", msg, flags=re.IGNORECASE)
    msg = re.sub(r"Bearer\s+[^\s]+", "Bearer ***", msg, flags=re.IGNORECASE)
    msg = re.sub(r"token['\"]?\s*[:=]\s*[^\s,}\]]+", "token=***", msg, flags=re.IGNORECASE)
    return msg[:max_len]
