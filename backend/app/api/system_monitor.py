from fastapi import APIRouter

from app.utils.system_monitor import system_monitor

router = APIRouter(
    prefix="/api/v1/system",
    tags=["System Monitoring"]
)


@router.get("/resources")
async def get_system_resources():
    return system_monitor.get_status()
