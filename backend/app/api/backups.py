from pathlib import Path

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import FileResponse

from app.api.audit import verify_admin_token
from app.config import settings
from app.storage.audit_logger import audit_logger
from app.storage.backup_service import (
    database_backup_service,
    BackupError,
)


router = APIRouter(
    prefix="/api/v1/admin/backups",
    tags=["Backup Management"],
)


@router.post("/full")
async def create_full_backup(x_admin_token: str = Header(default="")):
    verify_admin_token(x_admin_token)

    try:
        result = database_backup_service.create_full_backup()
        database_backup_service.delete_old_backups(keep_latest=10)

        audit_logger.log(
            event_type="backup_created",
            actor="administrator",
            resource_id=result.get("filename"),
            details={"filename": result.get("filename")},
        )

        return result

    except BackupError as exc:
        audit_logger.log(
            event_type="backup_creation_failed",
            actor="administrator",
            details={"error": str(exc)},
            status="failure",
        )
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/full")
async def list_full_backups(x_admin_token: str = Header(default="")):
    verify_admin_token(x_admin_token)

    backups = database_backup_service.list_full_backups()
    return {"total": len(backups), "backups": backups}


@router.get("/full/{filename}/download")
async def download_full_backup(
    filename: str,
    x_admin_token: str = Header(default=""),
):
    verify_admin_token(x_admin_token)

    if Path(filename).name != filename or not filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Invalid backup filename.")

    backup_path = settings.DATA_DIR / "backups" / filename

    if not backup_path.is_file() or backup_path.is_symlink():
        raise HTTPException(status_code=404, detail="Backup not found.")

    audit_logger.log(
        event_type="backup_downloaded",
        actor="administrator",
        resource_id=filename,
        details={"filename": filename},
    )

    return FileResponse(
        path=backup_path,
        filename=filename,
        media_type="application/zip",
    )


@router.delete("/full/{filename}")
async def delete_full_backup(
    filename: str,
    x_admin_token: str = Header(default=""),
):
    verify_admin_token(x_admin_token)

    if Path(filename).name != filename or not filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Invalid backup filename.")

    backup_path = settings.DATA_DIR / "backups" / filename

    if not backup_path.is_file() or backup_path.is_symlink():
        raise HTTPException(status_code=404, detail="Backup not found.")

    try:
        backup_path.unlink()

        audit_logger.log(
            event_type="backup_deleted",
            actor="administrator",
            resource_id=filename,
            details={"filename": filename},
        )

        return {"status": "success", "deleted": filename}

    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not delete backup.",
        ) from exc

