import json
import os
import sqlite3
from datetime import datetime, timezone

DATABASE_PATH = os.getenv("DATABASE_PATH", "data/tasks.db")


def get_connection():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)


def init_db():
    with get_connection() as conn:
        conn.execute(
            '''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                issue_number INTEGER NOT NULL,
                issue_title TEXT NOT NULL,
                repo TEXT NOT NULL,
                status TEXT NOT NULL,
                session_id TEXT,
                session_url TEXT,
                pr_url TEXT,
                raw_response TEXT
            )
            '''
        )


def record_task(issue_number, issue_title, repo, status, session_id=None, session_url=None, pr_url=None, raw_response=None):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute(
            '''
            INSERT INTO tasks (
                created_at, updated_at, issue_number, issue_title, repo, status,
                session_id, session_url, pr_url, raw_response
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''',
            (
                now,
                now,
                issue_number,
                issue_title,
                repo,
                status,
                session_id,
                session_url,
                pr_url,
                json.dumps(raw_response or {}),
            ),
        )


def list_tasks():
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()

    return [dict(row) for row in rows]


def get_summary():
    tasks = list_tasks()
    total = len(tasks)

    return {
        "total_tasks": total,
        "sessions_started": sum(1 for task in tasks if task["status"] in ("session_created", "dry_run")),
        "prs_recorded": sum(1 for task in tasks if task.get("pr_url")),
        "failed": sum(1 for task in tasks if task["status"] == "failed"),
        "latest_tasks": tasks[:5],
    }
