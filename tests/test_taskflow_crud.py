import os
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_ci.db")

from database import Base, get_session
from main import app
from models import Project, Task, Comment


@pytest.fixture
def test_client():
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)

    TestingSession = sessionmaker(bind=engine)

    def override_session():
        with TestingSession() as session:
            yield session

    app.dependency_overrides[get_session] = override_session

    try:
        with TestClient(app) as client:
            yield client, TestingSession
    finally:
        app.dependency_overrides.pop(get_session, None)
        engine.dispose()


def test_taskflow_full_cycle(test_client):
    client, TestingSession = test_client

    # Регистрация без настоящего Redis
    with patch(
        "routes.auth.send_welcome_email.delay",
        return_value=SimpleNamespace(id="test-task")
    ):
        response = client.post(
            "/auth/register",
            json={
                "email": "crud@example.com",
                "password": "123456"
            }
        )

    assert response.status_code == 200

    # Авторизация
    response = client.post(
        "/auth/login",
        data={
            "username": "crud@example.com",
            "password": "123456"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Создание проекта
    response = client.post(
        "/projects",
        json={"name": "Test Project"},
        headers=headers
    )
    assert response.status_code == 201
    project_id = response.json()["id"]

    # Создание задачи
    response = client.post(
        "/project-tasks",
        json={
            "title": "Test Task",
            "project_id": project_id
        },
        headers=headers
    )
    assert response.status_code == 201
    task_id = response.json()["id"]

    # Создание комментария
    response = client.post(
        "/comments",
        json={
            "text": "Test Comment",
            "task_id": task_id
        },
        headers=headers
    )
    assert response.status_code == 201
    comment_id = response.json()["id"]

    # Изменение статуса задачи
    response = client.patch(
        f"/project-tasks/{task_id}",
        json={"status": "done"},
        headers=headers
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"

    # Каскадное удаление
    response = client.delete(
        f"/projects/{project_id}",
        headers=headers
    )
    assert response.status_code == 204

    # Проверка непосредственно в тестовой базе
    with TestingSession() as session:
        assert session.get(Project, project_id) is None
        assert session.get(Task, task_id) is None
        assert session.get(Comment, comment_id) is None
