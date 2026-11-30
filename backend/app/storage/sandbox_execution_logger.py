import json
from datetime import datetime, timezone
from uuid import uuid4

from app.storage.database import get_connection


class SandboxExecutionLogger:

    def log_execution(
        self,
        duration_seconds,
        exit_code,
        success,
        code_length,
        error=None,
    ):
        execution_id = str(uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        with get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS sandbox_executions (
                    id TEXT PRIMARY KEY,
                    duration_seconds REAL NOT NULL,
                    exit_code INTEGER,
                    success INTEGER NOT NULL,
                    code_length INTEGER NOT NULL,
                    error TEXT,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                INSERT INTO sandbox_executions (
                    id,
                    duration_seconds,
                    exit_code,
                    success,
                    code_length,
                    error,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                execution_id,
                duration_seconds,
                exit_code,
                int(success),
                code_length,
                error,
                created_at,
            ))

        return execution_id

    def list_executions(self, limit=100):
        limit = max(1, min(int(limit), 1000))

        with get_connection() as connection:
            rows = connection.execute("""
                SELECT id, duration_seconds, exit_code, success,
                       code_length, error, created_at
                FROM sandbox_executions
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]


sandbox_execution_logger = SandboxExecutionLogger()
