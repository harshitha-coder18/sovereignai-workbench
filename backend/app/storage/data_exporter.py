import csv
import sqlite3
from pathlib import Path
from uuid import uuid4

from app.storage.database import DATABASE_PATH
from app.config import settings


class DataExportError(Exception):
    pass


class DataExportService:

    ALLOWED_TABLES = {
        "conversations",
        "messages",
        "documents",
        "generated_files",
        "tool_executions",
        "audit_logs",
    }

    def __init__(self):
        self.export_dir = settings.GENERATED_DIR / "exports"
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export_table(self, table_name: str):
        if table_name not in self.ALLOWED_TABLES:
            raise DataExportError(
                "Export of this database table is not permitted."
            )

        if not DATABASE_PATH.exists():
            raise DataExportError("Database does not exist.")

        filename = (
            f"{table_name}_{uuid4().hex[:8]}.csv"
        )

        output_path = self.export_dir / filename

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                cursor = connection.execute(
                    f'SELECT * FROM "{table_name}"'
                )

                headers = [
                    column[0]
                    for column in cursor.description
                ]

                with output_path.open(
                    "w",
                    newline="",
                    encoding="utf-8-sig",
                ) as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow(headers)

                    row_count = 0

                    for row in cursor:
                        # Prevent exported spreadsheet cells from
                        # being interpreted as executable formulas.
                        safe_row = []

                        for value in row:
                            if isinstance(value, str):
                                stripped = value.lstrip(
                                    " \t\r\n"
                                )

                                if stripped.startswith(
                                    ("=", "+", "-", "@")
                                ):
                                    value = "'" + value

                            safe_row.append(value)

                        writer.writerow(safe_row)
                        row_count += 1

            return {
                "status": "success",
                "filename": filename,
                "table": table_name,
                "rows_exported": row_count,
                "file_path": str(output_path),
            }

        except Exception as exc:
            output_path.unlink(missing_ok=True)

            raise DataExportError(
                f"Data export failed: {exc}"
            ) from exc


data_export_service = DataExportService()
