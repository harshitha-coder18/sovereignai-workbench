from fastapi import UploadFile

from app.perception.file_validator import file_validator
from app.perception.file_security import (
    file_security,
    FileSecurityError,
)
from app.perception.ingestion_service import (
    ingestion_service,
    IngestionError,
)


class SecureIngestionService:

    async def ingest(self, file: UploadFile):
        try:
            # First check file extension, size and content.
            validated = await file_validator.validate(file)

            # Inspect the actual file contents.
            file_security.validate(
                filename=validated["filename"],
                content=validated["content"],
            )

            # Only validated files reach the ingestion service.
            return await ingestion_service.ingest(file)

        except FileSecurityError as exc:
            raise IngestionError(
                f"File security validation failed: {exc}"
            ) from exc


secure_ingestion_service = SecureIngestionService()
