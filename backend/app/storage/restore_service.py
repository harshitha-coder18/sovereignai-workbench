import json
import shutil
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from app.config import settings
from app.storage.database import DATABASE_PATH


class RestoreError(Exception):
    pass


class BackupRestoreService:

    MAX_FILES = 100000
    MAX_UNCOMPRESSED_SIZE = 2 * 1024 * 1024 * 1024

    def restore_full_backup(self, backup_filename):
        if Path(backup_filename).name != backup_filename:
            raise RestoreError("Invalid backup filename.")

        backup_path = settings.DATA_DIR / "backups" / backup_filename

        if not backup_path.is_file() or backup_path.is_symlink():
            raise RestoreError("Backup file does not exist.")

        if not backup_filename.endswith(".zip"):
            raise RestoreError("A full ZIP backup is required.")

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

        targets = {
            "uploads": settings.UPLOAD_DIR,
            "generated": settings.GENERATED_DIR,
            "vector_store": settings.DATA_DIR / "vector_store",
        }

        backup_dir = settings.DATA_DIR / "backups"
        recovery_db = backup_dir / f"pre_restore_{timestamp}.db"

        with TemporaryDirectory(dir=backup_dir) as temporary:
            staging = Path(temporary)
            staged_db = staging / "database" / "sovereignai.db"

            for name in targets:
                (staging / name).mkdir(parents=True)

            try:
                self._extract_and_validate(backup_path, staging, staged_db)
                self._validate_database(staged_db)

                if DATABASE_PATH.exists():
                    with sqlite3.connect(DATABASE_PATH) as source:
                        with sqlite3.connect(recovery_db) as destination:
                            source.backup(destination)

                self._commit_restore(staging, staged_db, targets, timestamp)

                return {
                    "status": "success",
                    "message": "Full backup restored successfully.",
                    "recovery_database": (
                        recovery_db.name if recovery_db.exists() else None
                    ),
                }

            except Exception as exc:
                if isinstance(exc, RestoreError):
                    raise

                raise RestoreError(
                    f"Backup restoration failed: {exc}"
                ) from exc

    def _extract_and_validate(self, archive_path, staging, staged_db):
        allowed_roots = {
            "database",
            "uploads",
            "generated",
            "vector_store",
        }

        try:
            with zipfile.ZipFile(archive_path, "r") as archive:
                entries = archive.infolist()

                if len(entries) > self.MAX_FILES:
                    raise RestoreError("Backup contains too many files.")

                total_size = sum(item.file_size for item in entries)

                if total_size > self.MAX_UNCOMPRESSED_SIZE:
                    raise RestoreError("Backup exceeds the extraction limit.")

                names = set()

                for item in entries:
                    name = item.filename

                    if name in names:
                        raise RestoreError("Duplicate archive entry detected.")

                    names.add(name)

                    path = PurePosixPath(name)

                    if (
                        path.is_absolute()
                        or ".." in path.parts
                        or "\\" in name
                        or not path.parts
                    ):
                        raise RestoreError("Unsafe archive path detected.")

                    if name == "manifest.json":
                        continue

                    if path.parts[0] not in allowed_roots:
                        raise RestoreError("Unexpected archive content.")

                    if path.parts[0] == "database":
                        if name != "database/sovereignai.db":
                            raise RestoreError("Unexpected database archive entry.")

                    mode = item.external_attr >> 16

                    if mode & 0o170000 == 0o120000:
                        raise RestoreError("Symbolic links are not accepted.")

                if "manifest.json" not in names:
                    raise RestoreError("Backup manifest is missing.")

                manifest = json.loads(
                    archive.read("manifest.json").decode("utf-8")
                )

                if manifest.get("project") != "SovereignAI":
                    raise RestoreError("Backup project identity is invalid.")

                if "database/sovereignai.db" not in names:
                    raise RestoreError("Backup database is missing.")

                for item in entries:
                    if item.is_dir() or item.filename == "manifest.json":
                        continue

                    destination = staging.joinpath(*PurePosixPath(
                        item.filename
                    ).parts)

                    destination.parent.mkdir(parents=True, exist_ok=True)

                    with archive.open(item) as source:
                        with destination.open("wb") as output:
                            shutil.copyfileobj(source, output)

                if not staged_db.is_file():
                    raise RestoreError("Database extraction failed.")

        except (zipfile.BadZipFile, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RestoreError("Backup archive is invalid or damaged.") from exc

    @staticmethod
    def _validate_database(database_path):
        try:
            with sqlite3.connect(database_path) as connection:
                result = connection.execute(
                    "PRAGMA integrity_check"
                ).fetchone()

                if not result or result[0] != "ok":
                    raise RestoreError("Backup database integrity check failed.")

        except sqlite3.DatabaseError as exc:
            raise RestoreError("Backup database is invalid.") from exc

    def _commit_restore(self, staging, staged_db, targets, timestamp):
        replaced = []
        installed = []

        database_recovery = DATABASE_PATH.with_name(
            f"{DATABASE_PATH.name}.pre_restore_{timestamp}"
        )

        try:
            for name, target in targets.items():
                target.parent.mkdir(parents=True, exist_ok=True)

                old_path = target.with_name(
                    f"{target.name}.pre_restore_{timestamp}"
                )

                if target.exists():
                    target.replace(old_path)
                    replaced.append((target, old_path))

                staged_path = staging / name
                staged_path.replace(target)
                installed.append(target)

            if DATABASE_PATH.exists():
                DATABASE_PATH.replace(database_recovery)
                replaced.append((DATABASE_PATH, database_recovery))

            staged_db.replace(DATABASE_PATH)

        except Exception:
            DATABASE_PATH.unlink(missing_ok=True)

            for target in reversed(installed):
                shutil.rmtree(target, ignore_errors=True)

            for target, old_path in reversed(replaced):
                if old_path.exists():
                    old_path.replace(target)

            raise


backup_restore_service = BackupRestoreService()
