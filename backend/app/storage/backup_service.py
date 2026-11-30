import json
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from app.storage.database import DATABASE_PATH
from app.config import settings


class BackupError(Exception):
    pass


class DatabaseBackupService:

    def __init__(self):
        self.backup_dir = settings.DATA_DIR / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def _timestamp(self):
        return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    def _backup_database(self, destination_path):
        if not DATABASE_PATH.exists():
            raise BackupError("Database file does not exist.")

        with sqlite3.connect(DATABASE_PATH) as source:
            with sqlite3.connect(destination_path) as destination:
                source.backup(destination)

                result = destination.execute(
                    "PRAGMA integrity_check"
                ).fetchone()

                if not result or result[0] != "ok":
                    raise BackupError(
                        "Database backup integrity check failed."
                    )

    def create_backup(self):
        backup_path = (
            self.backup_dir /
            f"sovereignai_backup_{self._timestamp()}.db"
        )
        temporary_path = backup_path.with_suffix(".tmp")

        try:
            self._backup_database(temporary_path)
            temporary_path.replace(backup_path)

            return {
                "status": "success",
                "filename": backup_path.name,
                "size_bytes": backup_path.stat().st_size,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        except Exception as exc:
            temporary_path.unlink(missing_ok=True)

            if isinstance(exc, BackupError):
                raise

            raise BackupError(
                f"Database backup failed: {exc}"
            ) from exc

    def create_full_backup(self):
        if not DATABASE_PATH.exists():
            raise BackupError("Database file does not exist.")

        timestamp = self._timestamp()
        filename = f"sovereignai_full_backup_{timestamp}.zip"
        backup_path = self.backup_dir / filename
        temporary_archive = self.backup_dir / f".{filename}.tmp"

        directories = {
            "uploads": settings.UPLOAD_DIR,
            "generated": settings.GENERATED_DIR,
            "vector_store": settings.DATA_DIR / "vector_store",
        }

        try:
            with TemporaryDirectory(dir=self.backup_dir) as temp_dir:
                database_copy = Path(temp_dir) / "sovereignai.db"

                self._backup_database(database_copy)

                manifest = {
                    "project": "SovereignAI",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "database": "database/sovereignai.db",
                    "included_directories": list(directories.keys()),
                }

                with zipfile.ZipFile(
                    temporary_archive,
                    "w",
                    compression=zipfile.ZIP_DEFLATED,
                    compresslevel=6,
                ) as archive:

                    archive.write(
                        database_copy,
                        "database/sovereignai.db",
                    )

                    for archive_name, directory in directories.items():
                        if not directory.exists():
                            continue

                        for path in directory.rglob("*"):
                            if path.is_symlink() or not path.is_file():
                                continue

                            archive_name_in_zip = (
                                Path(archive_name) / path.relative_to(directory)
                            ).as_posix()

                            archive.write(path, archive_name_in_zip)

                    archive.writestr(
                        "manifest.json",
                        json.dumps(manifest, indent=2),
                    )

            with zipfile.ZipFile(temporary_archive, "r") as archive:
                corrupt_file = archive.testzip()

                if corrupt_file is not None:
                    raise BackupError(
                        f"Backup archive validation failed: {corrupt_file}"
                    )

            temporary_archive.replace(backup_path)

            return {
                "status": "success",
                "filename": backup_path.name,
                "size_bytes": backup_path.stat().st_size,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "backup_type": "full",
            }

        except Exception as exc:
            temporary_archive.unlink(missing_ok=True)

            if isinstance(exc, BackupError):
                raise

            raise BackupError(
                f"Full backup failed: {exc}"
            ) from exc

    def list_backups(self):
        backups = sorted(
            self.backup_dir.glob("sovereignai_backup_*.db"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )

        return [
            {
                "filename": path.name,
                "size_bytes": path.stat().st_size,
                "modified_at": datetime.fromtimestamp(
                    path.stat().st_mtime,
                    tz=timezone.utc,
                ).isoformat(),
            }
            for path in backups
        ]

    def list_full_backups(self):
        backups = sorted(
            self.backup_dir.glob("sovereignai_full_backup_*.zip"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )

        return [
            {
                "filename": path.name,
                "size_bytes": path.stat().st_size,
                "modified_at": datetime.fromtimestamp(
                    path.stat().st_mtime,
                    tz=timezone.utc,
                ).isoformat(),
            }
            for path in backups
        ]

    def delete_old_backups(self, keep_latest=10):
        if keep_latest < 1:
            raise ValueError("At least one backup must be retained.")

        deleted = []

        patterns = [
            "sovereignai_backup_*.db",
            "sovereignai_full_backup_*.zip",
        ]

        for pattern in patterns:
            backups = sorted(
                self.backup_dir.glob(pattern),
                key=lambda path: path.stat().st_mtime,
                reverse=True,
            )

            for backup in backups[keep_latest:]:
                backup.unlink()
                deleted.append(backup.name)

        return {
            "deleted_count": len(deleted),
            "deleted_files": deleted,
        }


database_backup_service = DatabaseBackupService()
