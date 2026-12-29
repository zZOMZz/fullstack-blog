import os

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import Settings
from app.main import create_app

SPECIAL_PASSWORD = "p@ss/word:1"


def unreachable_db() -> Settings:
    """指向一个没有数据库的端口，用来模拟数据库不可用。"""
    return Settings(
        postgres_host="127.0.0.1",
        postgres_port=1,
        postgres_user="blog",
        postgres_password=SecretStr(SPECIAL_PASSWORD),
        postgres_db="blog",
    )


def test_health_does_not_need_database() -> None:
    with TestClient(create_app(unreachable_db())) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_503_when_database_is_down() -> None:
    with TestClient(create_app(unreachable_db())) as client:
        response = client.get("/api/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable", "database": "unavailable"}


def test_password_with_special_characters_survives() -> None:
    assert unreachable_db().database_url.password == SPECIAL_PASSWORD


@pytest.mark.skipif("POSTGRES_PASSWORD" not in os.environ, reason="没有提供数据库配置")
def test_ready_with_real_database() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}
