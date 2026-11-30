from app.tools.tool_registry import tool_registry
from app.tools.tool_executor import tool_executor


class AgentToolRouter:

    def available_tools(self):
        return tool_registry.list_tools()

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict,
    ):
        if not tool_name or not tool_name.strip():
            raise ValueError("Tool name is required.")

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a dictionary.")

        registered_tools = tool_registry.list_tools()

        available_names = {
            tool.get("name")
            for tool in registered_tools
        }

        if tool_name not in available_names:
            raise ValueError(
                f"Tool '{tool_name}' is not registered."
            )

        return await tool_executor.execute(
            tool_name=tool_name,
            arguments=arguments,
        )


agent_tool_router = AgentToolRouter()
