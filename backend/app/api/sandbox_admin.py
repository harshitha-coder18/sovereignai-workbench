from fastapi import APIRouter, Header, HTTPException, Query

from app.api.audit import verify_admin_token
from app.storage.sandbox_execution_logger import sandbox_execution_logger


router = APIRouter(
    prefix="/api/v1/admin/sandbox",
    tags=["Sandbox Administration"],
)


@router.get("/executions")
async def list_sandbox_executions(
    x_admin_token: str = Header(default=""),
    limit: int = Query(default=100, ge=1, le=1000),
):
    verify_admin_token(x_admin_token)

    try:
        executions = sandbox_execution_logger.list_executions(limit=limit)

        total_success = sum(
            1 for item in executions if item["success"]
        )

        total_failed = len(executions) - total_success

        return {
            "total": len(executions),
            "successful": total_success,
            "failed": total_failed,
            "executions": executions,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve sandbox execution history.",
        ) from exc
