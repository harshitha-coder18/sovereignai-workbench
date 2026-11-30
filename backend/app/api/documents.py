from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.perception.document_processor import (
    document_processing_coordinator,
    DocumentProcessingError,
)
from app.storage.document_manager import document_manager
from app.storage.audit_logger import audit_logger
from app.rag.answer_generator import answer_generator


class PDFQuestionRequest(BaseModel):
    document_id: str
    question: str

router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"],
)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    try:
        result = await document_processing_coordinator.process_upload(file)

        audit_logger.log(
            event_type="document_uploaded",
            actor="local_user",
            details={"filename": file.filename},
            status="success",
        )

        return result

    except DocumentProcessingError as exc:
        audit_logger.log(
            event_type="document_upload_failed",
            actor="local_user",
            details={"filename": file.filename, "error": str(exc)},
            status="failure",
        )
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        audit_logger.log(
            event_type="document_upload_failed",
            actor="local_user",
            details={"filename": file.filename, "error": str(exc)},
            status="failure",
        )
        raise HTTPException(
            status_code=500,
            detail="An unexpected document upload error occurred.",
        ) from exc

    finally:
        await file.close()


@router.get("/")
async def list_documents():
    try:
        return {
            "documents": document_manager.list_documents()
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve documents.",
        ) from exc


@router.get("/{document_id}")
async def get_document(document_id: str):
    document = document_manager.get_document(document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    document.pop("file_path", None)

    return document


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    try:
        result = document_manager.delete_document(document_id)
    except Exception as exc:
        audit_logger.log(
            event_type="document_delete_failed",
            actor="local_user",
            resource_id=document_id,
            details={"error": str(exc)},
            status="failure",
        )
        raise

    if not result.get("success"):
        audit_logger.log(
            event_type="document_delete_failed",
            actor="local_user",
            resource_id=document_id,
            details={"message": result.get("message", "Document not found.")},
            status="failure",
        )
        raise HTTPException(
            status_code=404,
            detail=result.get("message", "Document not found."),
        )

    audit_logger.log(
        event_type="document_deleted",
        actor="local_user",
        resource_id=document_id,
        details={"filename": result.get("filename")},
        status="success",
    )

    return result




@router.post("/ask")
async def ask_pdf_question(request: PDFQuestionRequest):
    document = document_manager.get_document(request.document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    filename = document.get("filename", "")
    file_type = document.get("file_type", "")

    if not (
        filename.lower().endswith(".pdf")
        or file_type.lower() == "pdf"
        or "pdf" in file_type.lower()
    ):
        raise HTTPException(
            status_code=400,
            detail="PDF Intelligence only supports PDF documents.",
        )

    try:
        result = await answer_generator.answer(
            question=request.question,
            document_id=request.document_id,
        )
        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to answer the PDF question.",
        ) from exc


