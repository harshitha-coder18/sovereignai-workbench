from pathlib import Path

from fastapi import HTTPException, UploadFile


class FileValidator:
    ALLOWED_EXTENSIONS = {
        ".pdf",
        ".docx",
        ".pptx",
        ".txt",
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".tiff",
        ".tif",
    }

    MAX_FILE_SIZE = 50 * 1024 * 1024

    @classmethod
    async def validate(cls, file: UploadFile):
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required.",
            )

        extension = Path(file.filename).suffix.lower()

        if extension not in cls.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=415,
                detail=f"Unsupported file format: {extension}",
            )

        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty.",
            )

        if len(content) > cls.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File exceeds the maximum size of 50 MB.",
            )

        await file.seek(0)

        return {
            "filename": Path(file.filename).name,
            "extension": extension,
            "size": len(content),
            "content": content,
        }


file_validator = FileValidator()
