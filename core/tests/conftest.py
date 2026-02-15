"""
Базовые фикстуры для тестов.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def client():
    from main import app

    with TestClient(app) as c:
        yield c
