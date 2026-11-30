import sqlite3

from app.storage.database import DATABASE_PATH


class DatabaseMaintenanceService:

    def check_integrity(self):
        with sqlite3.connect(DATABASE_PATH) as connection:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()

            foreign_key_errors = connection.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()

        return {
            "database": DATABASE_PATH.name,
            "integrity": result[0] if result else "unknown",
            "foreign_key_errors": len(foreign_key_errors),
            "healthy": (
                bool(result)
                and result[0] == "ok"
                and len(foreign_key_errors) == 0
            ),
        }

    def get_statistics(self):
        with sqlite3.connect(DATABASE_PATH) as connection:
            connection.row_factory = sqlite3.Row

            tables = connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
            ).fetchall()

            statistics = {}

            for table in tables:
                table_name = table["name"]

                # Table names come from SQLite's own schema.
                quoted_name = '"' + table_name.replace('"', '""') + '"'

                count = connection.execute(
                    f"SELECT COUNT(*) FROM {quoted_name}"
                ).fetchone()[0]

                statistics[table_name] = count

        return {
            "database": DATABASE_PATH.name,
            "tables": statistics,
            "total_records": sum(statistics.values()),
        }

    def optimize(self):
        with sqlite3.connect(DATABASE_PATH) as connection:
            connection.execute("PRAGMA optimize")
            connection.execute("PRAGMA wal_checkpoint(PASSIVE)")

        return {
            "status": "success",
            "message": "Database optimization completed.",
        }


database_maintenance_service = DatabaseMaintenanceService()
