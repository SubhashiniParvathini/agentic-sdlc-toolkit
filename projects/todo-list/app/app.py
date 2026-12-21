"""Small demo Task API. SQLite is created locally on first startup."""
from __future__ import annotations
import os
import sqlite3
from contextlib import closing, asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Literal

DB_PATH = Path(os.getenv("TASK_DB_PATH", Path(__file__).with_name("tasks.db")))
UI_PATH = Path(__file__).with_name("static") / "index.html"
@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="To-do list", version="1.0.0", lifespan=lifespan)


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL CHECK(length(trim(title)) > 0),
            description TEXT NOT NULL DEFAULT '',
            completed INTEGER NOT NULL DEFAULT 0 CHECK(completed IN (0, 1)),
            priority TEXT NOT NULL DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high'))
        )""")
        columns = {row[1] for row in db.execute("PRAGMA table_info(tasks)")}
        if "priority" not in columns:
            db.execute("ALTER TABLE tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium'")
        db.commit()


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    priority: Literal["low", "medium", "high"] = "medium"


class TaskPriorityUpdate(BaseModel):
    priority: Literal["low", "medium", "high"]


class TaskUpdate(BaseModel):
    completed: bool


def as_dict(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "title": row["title"], "description": row["description"], "completed": bool(row["completed"]), "priority": row["priority"]}


@app.get("/")
def home() -> FileResponse:
    return FileResponse(UI_PATH, headers={"Cache-Control": "no-cache"})


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/tasks", status_code=201)
def create_task(payload: TaskCreate) -> dict:
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title cannot be blank")
    with closing(connect()) as db:
        cursor = db.execute("INSERT INTO tasks(title, description, priority) VALUES (?, ?, ?)", (title, payload.description, payload.priority))
        db.commit()
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return as_dict(row)


@app.get("/tasks")
def list_tasks() -> list[dict]:
    with closing(connect()) as db:
        return [as_dict(row) for row in db.execute("SELECT * FROM tasks ORDER BY id")]


@app.get("/tasks/{task_id}")
def get_task(task_id: int) -> dict:
    with closing(connect()) as db:
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return as_dict(row)


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, payload: TaskUpdate) -> dict:
    with closing(connect()) as db:
        cursor = db.execute("UPDATE tasks SET completed = ? WHERE id = ?", (int(payload.completed), task_id))
        db.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return as_dict(row)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    with closing(connect()) as db:
        cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        db.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")


@app.patch("/tasks/{task_id}/priority")
def update_task_priority(task_id: int, payload: TaskPriorityUpdate) -> dict:
    """Update a task's priority. Allowed values: low, medium, high."""
    with closing(connect()) as db:
        cursor = db.execute("UPDATE tasks SET priority = ? WHERE id = ?", (payload.priority, task_id))
        db.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return as_dict(row)
