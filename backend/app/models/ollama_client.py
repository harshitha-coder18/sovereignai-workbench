import httpx

from app.config import settings


class OllamaError(Exception):
    pass


class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self.default_model = settings.DEFAULT_MODEL
        self.timeout = 180.0

    async def check_connection(self):
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/tags"
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as exc:
            raise OllamaError(
                f"Cannot connect to Ollama: {exc}"
            ) from exc

    async def list_models(self):
        data = await self.check_connection()
        return data.get("models", [])

    async def chat(
        self,
        messages,
        model=None,
        temperature=0.2,
        stream=False,
    ):
        payload = {
            "model": model or self.default_model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature,
            },
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()
                return response.json()

        except httpx.HTTPStatusError as exc:
            raise OllamaError(
                f"Ollama returned HTTP {exc.response.status_code}: "
                f"{exc.response.text}"
            ) from exc

        except httpx.HTTPError as exc:
            raise OllamaError(
                f"Ollama request failed: {exc}"
            ) from exc

    async def generate(
        self,
        prompt,
        model=None,
        temperature=0.2,
    ):
        payload = {
            "model": model or self.default_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                )
                response.raise_for_status()
                return response.json()

        except httpx.HTTPStatusError as exc:
            raise OllamaError(
                f"Ollama returned HTTP {exc.response.status_code}: "
                f"{exc.response.text}"
            ) from exc

        except httpx.HTTPError as exc:
            raise OllamaError(
                f"Ollama generation failed: {exc}"
            ) from exc


ollama_client = OllamaClient()
