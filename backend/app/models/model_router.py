from app.config import settings
from app.models.ollama_client import ollama_client


class ModelRouter:

    def __init__(self):
        self.default_model = settings.DEFAULT_MODEL
        self.active_model = self.default_model

        self.task_models = {
            "document_qa": "qwen2.5:3b",
            "summarization": "qwen2.5:3b",
            "reasoning": "deepseek-r1:1.5b",
            "coding": "qwen2.5-coder:3b",
            "code_generation": "qwen2.5-coder:3b",
            "analysis": "phi4-mini:latest",
            "creative_writing": "llama3.2:3b",
        }

    def resolve_model(self, task="chat", requested_model=None):
        if requested_model:
            return requested_model

        if task == "chat":
            return self.active_model

        return self.task_models.get(task, self.active_model)

    async def get_available_models(self):
        models = await ollama_client.list_models()
        return [model.get("name") for model in models]

    async def select_model(self, model_name):
        available = await self.get_available_models()

        if model_name not in available:
            raise ValueError(
                f"Model '{model_name}' is not installed."
            )

        self.active_model = model_name

        return {
            "selected_model": self.active_model,
            "status": "available",
        }

    async def get_model_for_task(self, task="chat"):
        selected = self.resolve_model(task=task)
        available = await self.get_available_models()

        if selected in available:
            return selected

        if self.active_model in available:
            return self.active_model

        if self.default_model in available:
            return self.default_model

        raise RuntimeError("No available Ollama model found.")

    async def chat(
        self,
        messages,
        task="chat",
        model=None,
        temperature=0.2,
    ):
        if model:
            available = await self.get_available_models()

            if model not in available:
                raise ValueError(
                    f"Requested model '{model}' is not installed."
                )

            selected_model = model
        else:
            selected_model = await self.get_model_for_task(task)

        return await ollama_client.chat(
            messages=messages,
            model=selected_model,
            temperature=temperature,
        )

    async def generate(
        self,
        prompt,
        task="chat",
        model=None,
        temperature=0.2,
    ):
        if model:
            available = await self.get_available_models()

            if model not in available:
                raise ValueError(
                    f"Requested model '{model}' is not installed."
                )

            selected_model = model
        else:
            selected_model = await self.get_model_for_task(task)

        return await ollama_client.generate(
            prompt=prompt,
            model=selected_model,
            temperature=temperature,
        )


model_router = ModelRouter()
