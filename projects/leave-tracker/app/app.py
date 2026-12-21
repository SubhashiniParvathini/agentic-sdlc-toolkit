"""Leave tracker. One local page and a SQLite file created on first startup."""
from __future__ import annotations

import os
import sqlite3
from contextlib import asynccontextmanager, closing
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

DB_PATH = Path(os.getenv("LEAVE_DB_PATH", Path(__file__).with_name("leave.db")))
UI_PATH = Path(__file__).with_name("static") / "index.html"
LeaveType = Literal["annual", "sick", "unpaid"]
LeaveStatus = Literal["pending", "approved", "rejected"]


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Leave tracker", version="1.0.0", lifespan=lifespan)


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS leave_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL CHECK(length(trim(employee_name)) > 0),
                leave_type TEXT NOT NULL CHECK(leave_type IN ('annual', 'sick', 'unpaid')),
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL CHECK(end_date >= start_date),
                reason TEXT NOT NULL DEFAULT '' CHECK(length(reason) <= 100),
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected'))
            )"""
        )
        db.commit()


class LeaveCreate(BaseModel):
    employee_name: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str = Field(default="", max_length=100)


def as_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "employee_name": row["employee_name"],
        "leave_type": row["leave_type"],
        "start_date": row["start_date"],
        "end_date": row["end_date"],
        "reason": row["reason"],
        "status": row["status"],
    }


def fetch_one(db: sqlite3.Connection, request_id: int) -> sqlite3.Row | None:
    return db.execute("SELECT * FROM leave_requests WHERE id = ?", (request_id,)).fetchone()


@app.get("/")
def home() -> FileResponse:
    return FileResponse(UI_PATH, headers={"Cache-Control": "no-cache"})


@app.post("/requests", status_code=201)
def create_request(payload: LeaveCreate) -> dict:
    name = payload.employee_name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Employee name is required")
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=422, detail="End date cannot be before the start date")
    reason = payload.reason.strip()
    with closing(connect()) as db:
        cursor = db.execute(
            """INSERT INTO leave_requests
               (employee_name, leave_type, start_date, end_date, reason, status)
               VALUES (?, ?, ?, ?, ?, 'pending')""",
            (name, payload.leave_type, payload.start_date.isoformat(), payload.end_date.isoformat(), reason),
        )
        db.commit()
        row = fetch_one(db, cursor.lastrowid)
        return as_dict(row)


@app.get("/requests")
def list_requests() -> list[dict]:
    with closing(connect()) as db:
        return [as_dict(row) for row in db.execute("SELECT * FROM leave_requests ORDER BY id")]


def set_status(request_id: int, status: LeaveStatus) -> dict:
    with closing(connect()) as db:
        row = fetch_one(db, request_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Request not found")
        if row["status"] != "pending":
            raise HTTPException(status_code=409, detail="Only a pending request can be changed")
        cursor = db.execute(
            "UPDATE leave_requests SET status = ? WHERE id = ? AND status = 'pending'",
            (status, request_id),
        )
        db.commit()
        if cursor.rowcount != 1:
            raise HTTPException(status_code=409, detail="Only a pending request can be changed")
        updated = fetch_one(db, request_id)
        return as_dict(updated)


@app.post("/requests/{request_id}/approve")
def approve_request(request_id: int) -> dict:
    return set_status(request_id, "approved")


@app.post("/requests/{request_id}/reject")
def reject_request(request_id: int) -> dict:
    return set_status(request_id, "rejected")


@app.delete("/requests/{request_id}", status_code=204)
def delete_request(request_id: int) -> None:
    with closing(connect()) as db:
        row = fetch_one(db, request_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Request not found")
        if row["status"] != "pending":
            raise HTTPException(status_code=409, detail="Only a pending request can be deleted")
        cursor = db.execute("DELETE FROM leave_requests WHERE id = ? AND status = 'pending'", (request_id,))
        db.commit()
        if cursor.rowcount != 1:
            raise HTTPException(status_code=409, detail="Only a pending request can be deleted")
