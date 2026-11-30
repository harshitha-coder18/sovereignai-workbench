from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.models.model_manager import (
    model_manager,
)
from app.models.ollama_client import OllamaError


router = APIRouter(
    prefix="/api/v1/models",
    tags=["Model Management"],
)


class ModelSelectionRequest(BaseModel):
    model_name: str = Field(min_length=1, max_length=200)


@router.get("/")
async def list_models():
    try:
        models = await model_manager.list_models()

        return {
            "provider": "ollama",
            "total": len(models),
            "models": models,
        }

    except OllamaError as exc:
        raise HTTPException(
            status_code=503,
            detail="Local Ollama service is unavailable.",
        ) from exc


@router.get("/default")
async def get_default_model():
    try:
        return await model_manager.get_default_model()

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except (RuntimeError, OllamaError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to access the default model.",
        ) from exc


@router.post("/select")
async def select_model(request: ModelSelectionRequest):
    try:
        return await model_manager.select_model(
            request.model_name
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    except OllamaError as exc:
        raise HTTPException(
            status_code=503,
            detail="Local Ollama service is unavailable.",
        ) from exc
