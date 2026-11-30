import json
from datetime import datetime, timezone
from uuid import uuid4

from app.storage.database import get_connection
from app.tools.tool_registry import tool_registry


class ToolExecutionError(Exception):
    pass


class ToolExecutor:

    async def execute(self, tool_name: str, arguments: dict):
        execution_id = str(uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        input_data = json.dumps(
            arguments,
            ensure_ascii=False,
            default=str,
        )

        try:
            result = await tool_registry.execute(
                tool_name,
                **arguments,
            )

            output_data = json.dumps(
                result,
                ensure_ascii=False,
                default=str,
            )

            self._save_execution(
                execution_id=execution_id,
                tool_name=tool_name,
                input_data=input_data,
                output_data=output_data,
                status="success",
                created_at=created_at,
            )

            return {
                "execution_id": execution_id,
                "tool_name": tool_name,
                "result": result,
                "status": "success",
            }

        except Exception as exc:
            self._save_execution(
                execution_id=execution_id,
                tool_name=tool_name,
                input_data=input_data,
                output_data=json.dumps({"error": str(exc)}),
                status="failed",
                created_at=created_at,
            )

            raise ToolExecutionError(
                f"Tool '{tool_name}' execution failed: {exc}"
            ) from exc

    @staticmethod
    def _save_execution(
        execution_id,
        tool_name,
        input_data,
        output_data,
        status,
        created_at,
    ):
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO tool_executions (
                    id,
                    tool_name,
                    input_data,
                    output_data,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    execution_id,
                    tool_name,
                    input_data,
                    output_data,
                    status,
                    created_at,
                ),
            )


tool_executor = ToolExecutor()
