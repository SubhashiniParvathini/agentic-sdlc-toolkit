from importlib import import_module

from fastapi.testclient import TestClient

leave_app = import_module("projects.leave-tracker.app.app")


def client_for(tmp_path, monkeypatch, name="leave.db"):
    monkeypatch.setattr(leave_app, "DB_PATH", tmp_path / name)
    leave_app.init_db()
    return TestClient(leave_app.app), leave_app


def create(client, **overrides):
    payload = {
        "employee_name": "Asha Rao",
        "leave_type": "annual",
        "start_date": "2026-06-01",
        "end_date": "2026-06-03",
        "reason": "Family visit",
    }
    payload.update(overrides)
    return client.post("/requests", json=payload)


def test_home_page_serves_leave_ui(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    page = response.text
    assert "Leave tracker" in page
    assert 'id="count-all"' in page
    assert 'id="count-pending"' in page
    assert 'id="count-approved"' in page
    assert 'id="count-rejected"' in page
    assert "Nothing in this filter." in page


def test_ac01_valid_request_is_stored_as_pending(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    created = create(client)
    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "pending"
    assert body["employee_name"] == "Asha Rao"
    assert body["leave_type"] == "annual"
    listed = client.get("/requests")
    assert listed.status_code == 200
    assert listed.json() == [body]


def test_ac02_blank_name_and_long_reason_are_not_saved(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    blank = create(client, employee_name="   ")
    assert blank.status_code == 422
    long_reason = create(client, reason="x" * 101)
    assert long_reason.status_code == 422
    assert client.get("/requests").json() == []


def test_reason_of_100_characters_is_saved(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    reason = "x" * 100
    response = create(client, reason=reason)
    assert response.status_code == 201
    assert response.json()["reason"] == reason


def test_ac03_end_date_before_start_is_not_saved(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    response = create(client, start_date="2026-06-05", end_date="2026-06-01")
    assert response.status_code == 422
    assert client.get("/requests").json() == []


def test_unknown_leave_type_is_not_saved(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    response = create(client, leave_type="holiday")
    assert response.status_code == 422
    assert client.get("/requests").json() == []


def test_same_day_leave_is_allowed(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    response = create(client, start_date="2026-06-01", end_date="2026-06-01", reason="")
    assert response.status_code == 201
    assert response.json()["reason"] == ""


def test_ac06_approve_keeps_the_request(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    request_id = create(client).json()["id"]
    approved = client.post(f"/requests/{request_id}/approve")
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    listed = client.get("/requests").json()
    assert len(listed) == 1
    assert listed[0]["status"] == "approved"


def test_ac07_reject_keeps_the_request(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    request_id = create(client).json()["id"]
    rejected = client.post(f"/requests/{request_id}/reject")
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "rejected"
    assert client.get("/requests").json()[0]["status"] == "rejected"


def test_ac08_delete_only_a_pending_request(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    pending_id = create(client, employee_name="Pending person").json()["id"]
    approved_id = create(client, employee_name="Approved person").json()["id"]
    client.post(f"/requests/{approved_id}/approve")

    deleted = client.delete(f"/requests/{pending_id}")
    assert deleted.status_code == 204
    kept = client.delete(f"/requests/{approved_id}")
    assert kept.status_code == 409

    listed = client.get("/requests").json()
    assert [row["id"] for row in listed] == [approved_id]
    assert listed[0]["status"] == "approved"


def test_ac09_request_survives_a_new_client(tmp_path, monkeypatch):
    client, leave_app = client_for(tmp_path, monkeypatch, "persist.db")
    created = create(client).json()
    again = TestClient(leave_app.app)
    listed = again.get("/requests").json()
    assert listed == [created]


def test_missing_or_decided_request_is_left_unchanged(tmp_path, monkeypatch):
    client, _ = client_for(tmp_path, monkeypatch)
    request_id = create(client).json()["id"]
    client.post(f"/requests/{request_id}/reject")
    before = client.get("/requests").json()

    assert client.post(f"/requests/{request_id}/approve").status_code == 409
    assert client.post(f"/requests/{request_id}/reject").status_code == 409
    assert client.delete(f"/requests/{request_id}").status_code == 409
    assert client.post("/requests/999/approve").status_code == 404
    assert client.delete("/requests/999").status_code == 404
    assert client.get("/requests").json() == before
