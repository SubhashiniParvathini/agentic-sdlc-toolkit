from fastapi.testclient import TestClient


def test_home_page_serves_task_ui(tmp_path, monkeypatch):
    import app as task_app
    monkeypatch.setattr(task_app, "DB_PATH", tmp_path / "test.db")
    task_app.init_db()
    client = TestClient(task_app.app)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "<h1>Tasks</h1>" in response.text


def test_task_crud(tmp_path, monkeypatch):
    import app as task_app
    monkeypatch.setattr(task_app, "DB_PATH", tmp_path / "test.db")
    task_app.init_db()
    client = TestClient(task_app.app)

    created = client.post("/tasks", json={"title": "Prepare capstone", "description": "Build agent workflow"})
    assert created.status_code == 201
    task_id = created.json()["id"]
    assert created.json()["completed"] is False

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    updated = client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert updated.status_code == 200
    assert updated.json()["completed"] is True

    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 204
    missing = client.get(f"/tasks/{task_id}")
    assert missing.status_code == 404


def test_task_priority_defaults_and_can_be_updated(tmp_path, monkeypatch):
    import app as task_app
    monkeypatch.setattr(task_app, "DB_PATH", tmp_path / "priority.db")
    task_app.init_db()
    client = TestClient(task_app.app)

    created = client.post("/tasks", json={"title": "Review release", "description": "Check priority"})
    assert created.status_code == 201
    task_id = created.json()["id"]
    assert created.json()["priority"] == "medium"

    updated = client.patch(f"/tasks/{task_id}/priority", json={"priority": "high"})
    assert updated.status_code == 200
    assert updated.json()["priority"] == "high"

    invalid = client.patch(f"/tasks/{task_id}/priority", json={"priority": "urgent"})
    assert invalid.status_code == 422


def test_priority_update_missing_task_returns_404(tmp_path, monkeypatch):
    import app as task_app
    monkeypatch.setattr(task_app, "DB_PATH", tmp_path / "missing.db")
    task_app.init_db()
    client = TestClient(task_app.app)
    response = client.patch("/tasks/999/priority", json={"priority": "low"})
    assert response.status_code == 404
