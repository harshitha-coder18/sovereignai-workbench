from app.models.ollama_client import (
    ollama_client,
    OllamaError,
)
from app.config import settings


class ModelManager:

    async def list_models(self):
        models = await ollama_client.list_models()

        return [
            {
                "name": model.get("name"),
                "size": model.get("size"),
                "modified_at": model.get("modified_at"),
                "is_default": (
                    model.get("name") == settings.DEFAULT_MODEL
                ),
            }
            for model in models
        ]

    async def is_available(self, model_name: str):
        if not model_name or not model_name.strip():
            return False

        models = await self.list_models()

        return any(
            model["name"] == model_name
            for model in models
        )

    async def select_model(self, model_name: str):
        if not model_name or not model_name.strip():
            raise ValueError("Model name is required.")

        try:
            available = await self.is_available(model_name)

        except OllamaError as exc:
            raise RuntimeError(
                "Cannot connect to the local Ollama service."
            ) from exc

        if not available:
            raise ValueError(
                f"Model '{model_name}' is not installed in Ollama."
            )

        return {
            "selected_model": model_name,
            "provider": "ollama",
            "status": "available",
        }

    async def get_default_model(self):
        return await self.select_model(
            settings.DEFAULT_MODEL
        )


model_manager = ModelManager()
