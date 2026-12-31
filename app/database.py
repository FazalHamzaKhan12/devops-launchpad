"""Lightweight SQLite persistence layer for tasks."""

from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
import sqlite3
from typing import Iterator

from app.schemas import TaskCreate, TaskPriority, TaskResponse, TaskUpdate


class TaskRepository:
    """Handles SQLite storage operations for tasks."""

    def __init__(self, database_path: str) -> None:
        self.database_path = database_path

    def init_db(self) -> None:
        """Create the database directory and tasks table if they do not exist."""
        db_file = Path(self.database_path)
        if self.database_path != ":memory:":
            db_file.parent.mkdir(parents=True, exist_ok=True)

        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    priority TEXT NOT NULL DEFAULT 'medium',
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def check_connection(self) -> bool:
        """Verify that the database can execute a simple query."""
        try:
            with self._connect() as conn:
                conn.execute("SELECT 1")
            return True
        except sqlite3.Error:
            return False

    def create(self, payload: TaskCreate) -> TaskResponse:
        """Insert a new task and return the stored record."""
        now = datetime.now(UTC).isoformat()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO tasks (title, description, priority, completed, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.title,
                    payload.description,
                    payload.priority.value,
                    int(payload.completed),
                    now,
                    now,
                ),
            )
            conn.commit()
            task_id = cursor.lastrowid

        task = self.get(int(task_id))
        assert task is not None  # Inserted row must exist
        return task

    def list_tasks(
        self,
        *,
        completed: bool | None = None,
        priority: TaskPriority | None = None,
    ) -> list[TaskResponse]:
        """Return tasks ordered newest first, with optional filters."""
        clauses: list[str] = []
        params: list[object] = []

        if completed is not None:
            clauses.append("completed = ?")
            params.append(int(completed))

        if priority is not None:
            clauses.append("priority = ?")
            params.append(priority.value)

        query = "SELECT * FROM tasks"
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY id DESC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return [self._row_to_task(row) for row in rows]

    def get(self, task_id: int) -> TaskResponse | None:
        """Fetch a single task by ID, or None if it does not exist."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return self._row_to_task(row) if row is not None else None

    def update(self, task_id: int, payload: TaskUpdate) -> TaskResponse | None:
        """Apply partial updates to an existing task."""
        existing = self.get(task_id)
        if existing is None:
            return None

        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            return existing

        new_title = updates.get("title", existing.title)
        new_description = updates.get("description", existing.description)
        new_priority = updates.get("priority", existing.priority)
        new_completed = updates.get("completed", existing.completed)
        now = datetime.now(UTC).isoformat()

        priority_value = (
            new_priority.value if isinstance(new_priority, TaskPriority) else str(new_priority)
        )

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, priority = ?, completed = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    new_title,
                    new_description,
                    priority_value,
                    int(new_completed),
                    now,
                    task_id,
                ),
            )
            conn.commit()

        return self.get(task_id)

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID. Returns True if a row was deleted."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            return cursor.rowcount > 0

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.database_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> TaskResponse:
        return TaskResponse(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            priority=TaskPriority(row["priority"]),
            completed=bool(row["completed"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )
