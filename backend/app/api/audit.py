import hmac
import os

from fastapi import APIRouter, Header, HTTPException, Query

from app.storage.audit_logger import audit_logger


router = APIRouter(
    prefix="/api/v1/admin/audit",
    tags=["Audit Logs"],
)


def verify_admin_token(token: str):
    admin_token = os.getenv("AUDIT_ADMIN_TOKEN", "")

    if not admin_token:
        raise HTTPException(
            status_code=503,
            detail="Administrator access is not configured.",
        )

    if not token or not hmac.compare_digest(token, admin_token):
        raise HTTPException(
            status_code=403,
            detail="Administrator access denied.",
        )


@router.get("/")
async def get_audit_logs(
    x_admin_token: str = Header(default=""),
    limit: int = Query(default=100, ge=1, le=1000),
    event_type: str | None = Query(default=None, max_length=100),
):
    verify_admin_token(x_admin_token)

    try:
        logs = audit_logger.list_logs(
            limit=limit,
            event_type=event_type,
        )

        return {
            "total": len(logs),
            "logs": logs,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc
