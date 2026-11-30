from app.tools.tool_registry import tool_registry
from app.tools.calculator import calculator_tool


def register_builtin_tools():
    tool_registry.register(
        name="calculator",
        description=(
            "Safely evaluates mathematical expressions "
            "using Python."
        ),
        function=calculator_tool.calculate,
    )


register_builtin_tools()
