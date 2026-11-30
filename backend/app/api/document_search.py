from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.rag.document_search import (
    document_search_service,
)


router = APIRouter(
    prefix="/api/v1/search",
    tags=["Document Search"],
)


class DocumentSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=5000)
    top_k: int = Field(default=5, ge=1, le=20)
    min_score: float | None = Field(default=None, ge=-1, le=1)


@router.post("/documents")
async def search_documents(request: DocumentSearchRequest):
    try:
        return document_search_service.search(
            query=request.query,
            top_k=request.top_k,
            min_score=request.min_score,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Document search failed.",
        ) from exc
