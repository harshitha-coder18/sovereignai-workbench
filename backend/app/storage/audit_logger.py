import json
from datetime import datetime, timezone
from uuid import uuid4

from app.storage.database import get_connection


class AuditLogger:

    def initialize(self):
        with get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL DEFAULT 'system',
                    resource_id TEXT,
                    details TEXT,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_audit_event_type
                ON audit_logs(event_type)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_audit_created_at
                ON audit_logs(created_at)
            """)

    def log(
        self,
        event_type,
        actor="system",
        resource_id=None,
        details=None,
        status="success",
    ):
        if not event_type or not event_type.strip():
            raise ValueError("Event type is required.")

        log_id = str(uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        serialized_details = json.dumps(
            details or {},
            ensure_ascii=False,
            default=str,
        )

        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO audit_logs (
                    id,
                    event_type,
                    actor,
                    resource_id,
                    details,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    log_id,
                    event_type,
                    actor,
                    resource_id,
                    serialized_details,
                    status,
                    created_at,
                ),
            )

        return {
            "id": log_id,
            "event_type": event_type,
            "status": status,
            "created_at": created_at,
        }

    def list_logs(self, limit=100, event_type=None):
        if not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000.")

        with get_connection() as connection:
            if event_type:
                rows = connection.execute(
                    """
                    SELECT * FROM audit_logs
                    WHERE event_type = ?
                    ORDER BY created_at DESC
                    LIMIT ?
                    """,
                    (event_type, limit),
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT * FROM audit_logs
                    ORDER BY created_at DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()

        results = []

        for row in rows:
            item = dict(row)

            try:
                item["details"] = json.loads(
                    item["details"] or "{}"
                )
            except json.JSONDecodeError:
                item["details"] = {}

            results.append(item)

        return results


audit_logger = AuditLogger()
