from fastapi import APIRouter, Header, HTTPException

from app.api.audit import verify_admin_token
from app.storage.database_maintenance import database_maintenance_service
from app.storage.maintenance_report import run_maintenance_report


router = APIRouter(
    prefix="/api/v1/admin/maintenance",
    tags=["Database Maintenance"],
)


@router.get("/report")
async def maintenance_report(
    x_admin_token: str = Header(default=""),
):
    verify_admin_token(x_admin_token)

    try:
        return run_maintenance_report()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Database maintenance report failed.",
        ) from exc


@router.post("/optimize")
async def optimize_database(
    x_admin_token: str = Header(default=""),
):
    verify_admin_token(x_admin_token)

    try:
        return database_maintenance_service.optimize()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Database optimization failed.",
        ) from exc
