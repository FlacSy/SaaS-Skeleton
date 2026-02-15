"""Утилиты для работы с паролями."""

import bcrypt


def hash_password(password: str) -> str:
    """Хеширует пароль с bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    """Проверяет пароль против хеша."""
    return bcrypt.checkpw(plain.encode(), hashed.encode())
