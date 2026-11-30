from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.generators.file_generator import file_generator
from app.storage.file_service import file_service


router = APIRouter(
    prefix="/api/v1/files",
    tags=["File Generation"],
)


class WordRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=300)
    paragraphs: list[str] = Field(min_length=1, max_length=200)


class ExcelRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=100)
    sheet_name: str = Field(default="Sheet1", max_length=31)
    rows: list[list[str | int | float | None]] = Field(
        min_length=1,
        max_length=1000,
    )


class PowerPointRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=100)
    slides: list[dict[str, str]] = Field(
        min_length=1,
        max_length=100,
    )


@router.post("/word")
async def generate_word(request: WordRequest):
    try:
        return file_generator.create_word(
            filename=request.filename,
            title=request.title,
            paragraphs=request.paragraphs,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Word document generation failed.",
        ) from exc


@router.post("/excel")
async def generate_excel(request: ExcelRequest):
    try:
        return file_generator.create_excel(
            filename=request.filename,
            sheet_name=request.sheet_name,
            rows=request.rows,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Excel generation failed.",
        ) from exc


@router.post("/powerpoint")
async def generate_powerpoint(request: PowerPointRequest):
    try:
        return file_generator.create_powerpoint(
            filename=request.filename,
            slides=request.slides,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="PowerPoint generation failed.",
        ) from exc


@router.get("/download/{file_id}")
async def download_generated_file(file_id: str):
    try:
        file_info = file_service.get_generated_file(file_id)

        if file_info is None:
            raise HTTPException(
                status_code=404,
                detail="Generated file not found.",
            )

        return FileResponse(
            path=file_info["path"],
            filename=file_info["filename"],
        )

    except PermissionError as exc:
        raise HTTPException(
            status_code=403,
            detail="File access denied.",
        ) from exc

class PDFRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=300)
    paragraphs: list[str] = Field(min_length=1, max_length=200)


class TextRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=1, max_length=50000)


@router.post("/pdf")
async def generate_pdf(request: PDFRequest):
    try:
        return file_generator.create_pdf(
            filename=request.filename,
            title=request.title,
            paragraphs=request.paragraphs,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="PDF generation failed.",
        ) from exc


@router.post("/text")
async def generate_text(request: TextRequest):
    try:
        return file_generator.create_text(
            filename=request.filename,
            title=request.title,
            content=request.content,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Text file generation failed.",
        ) from exc
