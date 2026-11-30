import httpx

from app.config import settings


class OllamaMonitor:

    async def get_status(self):
        base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        configured_model = settings.DEFAULT_MODEL

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(
                    f"{base_url}/api/tags"
                )
                response.raise_for_status()

                data = response.json()
                models = data.get("models", [])

                model_names = [
                    model.get("name", "")
                    for model in models
                ]

                model_available = (
                    configured_model in model_names
                )

                return {
                    "status": "connected",
                    "url": base_url,
                    "configured_model": configured_model,
                    "model_available": model_available,
                    "available_models": model_names,
                }

        except Exception as exc:
            return {
                "status": "disconnected",
                "url": base_url,
                "configured_model": configured_model,
                "model_available": False,
                "available_models": [],
                "error": str(exc),
            }


ollama_monitor = OllamaMonitor()
