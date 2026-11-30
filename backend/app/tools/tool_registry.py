from typing import Any, Callable


class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, dict[str, Any]] = {}

    def register(
        self,
        name: str,
        description: str,
        function: Callable,
    ):
        if not name or not name.strip():
            raise ValueError("Tool name is required.")

        if not callable(function):
            raise ValueError("Tool must be callable.")

        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        self._tools[name] = {
            "name": name,
            "description": description,
            "function": function,
        }

    def get(self, name: str):
        return self._tools.get(name)

    def list_tools(self):
        return [
            {
                "name": tool["name"],
                "description": tool["description"],
            }
            for tool in self._tools.values()
        ]

    async def execute(self, name: str, **kwargs):
        tool = self.get(name)

        if tool is None:
            raise ValueError(f"Unknown tool: {name}")

        result = tool["function"](**kwargs)

        if hasattr(result, "__await__"):
            result = await result

        return result

    def unregister(self, name: str):
        if name not in self._tools:
            return False

        del self._tools[name]
        return True


tool_registry = ToolRegistry()
