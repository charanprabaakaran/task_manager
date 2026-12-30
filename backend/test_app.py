import os
import tempfile

# set before importing the app, because app.py creates the database on import
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "import.db")

import pytest
import app as task_app

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(task_app, "DB_PATH", str(tmp_path / "test.db"))
    task_app.init_db()
    return task_app.app.test_client()

def test_health(client):
    assert client.get("/health").status_code == 200

def test_add_and_list_task(client):
    response = client.post("/api/tasks", json={"title": "Learn CI"})
    assert response.status_code == 201
    tasks = client.get("/api/tasks").get_json()["tasks"]
    assert tasks[0]["title"] == "Learn CI"

def test_empty_title_rejected(client):
    response = client.post("/api/tasks", json={"title": "   "})
    assert response.status_code == 400
    
def test_number_title_rejected(client):
    response = client.post("/api/tasks", json={"title": 123})
    assert response.status_code == 400