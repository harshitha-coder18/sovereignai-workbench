from fastapi import APIRouter

from app.utils.system_monitor import system_monitor
from app.utils.ollama_monitor import ollama_monitor
from app.storage.database_maintenance import database_maintenance_service

router = APIRouter(
    prefix="/api/v1/system",
    tags=["Diagnostics"]
)


@router.get("/diagnostics")
async def diagnostics():
    integrity = database_maintenance_service.check_integrity()
    resources = system_monitor.get_status()
    ollama = await ollama_monitor.get_status()

    database_healthy = integrity.get("healthy", False)
    ollama_healthy = (
        ollama.get("status") == "connected"
        and ollama.get("model_available", False)
    )

    overall_status = (
        "healthy"
        if database_healthy and ollama_healthy
        else "degraded"
    )

    return {
        "application": "SovereignAI",
        "status": overall_status,
        "components": {
            "backend": "running",
            "database": (
                "healthy" if database_healthy else "warning"
            ),
            "ollama": ollama.get("status"),
            "model": (
                "available"
                if ollama.get("model_available")
                else "unavailable"
            ),
        },
        "database_details": integrity,
        "system_resources": resources,
        "ai_engine_details": ollama,
    }
