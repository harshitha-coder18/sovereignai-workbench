from fastapi import APIRouter

from app.utils.ollama_monitor import ollama_monitor

router = APIRouter(
    prefix="/api/v1/system",
    tags=["AI Engine Monitoring"]
)


@router.get("/ollama")
async def get_ollama_status():
    return await ollama_monitor.get_status()
