from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.models.ollama_client import ollama_client, OllamaError
from app.models.model_router import model_router
from app.rag.rag_engine import rag_engine
from app.tools.tool_registry import tool_registry


router = APIRouter(
    prefix="/api/v1/system",
    tags=["System"],
)


class ModelSelectionRequest(BaseModel):
    model: str


@router.get("/")
async def system_information():
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "description": settings.PROJECT_DESCRIPTION,
        "environment": "local",
        "llm_provider": "ollama",
        "default_model": model_router.active_model,
        "embedding_model": settings.EMBEDDING_MODEL,
        "privacy": "on-premise",
    }


@router.get("/health")
async def system_health():
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
    }


@router.get("/models")
async def available_models():
    try:
        models = await ollama_client.list_models()

        return {
            "provider": "ollama",
            "connected": True,
            "default_model": model_router.active_model,
            "models": [
                {
                    "name": model.get("name"),
                    "size": model.get("size"),
                    "modified_at": model.get("modified_at"),
                }
                for model in models
            ],
        }

    except OllamaError:
        return {
            "provider": "ollama",
            "connected": False,
            "default_model": model_router.active_model,
            "models": [],
        }


@router.post("/models/select")
async def select_model(request: ModelSelectionRequest):
    try:
        return await model_router.select_model(request.model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/vector-store")
async def vector_store_information():
    return rag_engine.get_statistics()


@router.get("/tools")
async def available_tools():
    return {
        "tools": tool_registry.list_tools(),
        "total": len(tool_registry.list_tools()),
    }
