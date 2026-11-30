from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_projects_without_token():
    response = client.get("/projects")
    assert response.status_code == 401


def test_tasks_without_token():
    response = client.get("/project-tasks")
    assert response.status_code == 401


def test_comments_without_token():
    response = client.get("/comments")
    assert response.status_code == 401
