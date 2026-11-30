from fastapi import APIRouter, HTTPException, Query

from app.perception.file_preview import (
    file_preview_service,
    FilePreviewError,
)


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Document Preview"],
)


@router.get("/{document_id}/preview")
async def preview_document(
    document_id: str,
    max_characters: int = Query(
        default=3000,
        ge=100,
        le=10000,
    ),
):
    try:
        return file_preview_service.preview(
            document_id=document_id,
            max_characters=max_characters,
        )

    except FilePreviewError as exc:
        message = str(exc)

        status_code = (
            404 if "not found" in message.lower() else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=message,
        ) from exc
