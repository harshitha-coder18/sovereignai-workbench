from app.config import settings


class SystemConfigManager:

    def get_configuration(self):
        return {
            "project": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "environment": "local",
            "host": settings.HOST,
            "port": settings.PORT,
            "llm_provider": "ollama",
            "ollama_base_url": settings.OLLAMA_BASE_URL,
            "default_model": settings.DEFAULT_MODEL,
            "embedding_model": settings.EMBEDDING_MODEL,
            "data_directory": str(settings.DATA_DIR),
            "upload_directory": str(settings.UPLOAD_DIR),
            "generated_directory": str(settings.GENERATED_DIR),
            "privacy_mode": "on-premise",
        }

    def validate_configuration(self):
        errors = []

        if not settings.DEFAULT_MODEL.strip():
            errors.append("Default model is not configured.")

        if not settings.OLLAMA_BASE_URL.startswith(
            ("http://", "https://")
        ):
            errors.append("Ollama URL is invalid.")

        if not settings.EMBEDDING_MODEL.strip():
            errors.append("Embedding model is not configured.")

        for directory in (
            settings.DATA_DIR,
            settings.UPLOAD_DIR,
            settings.GENERATED_DIR,
        ):
            try:
                directory.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                errors.append(
                    f"Cannot create required directory: {directory}"
                )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
        }


system_config_manager = SystemConfigManager()
