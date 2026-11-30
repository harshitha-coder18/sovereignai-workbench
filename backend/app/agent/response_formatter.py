from typing import Any

from app.verification.citation_formatter import citation_formatter


class AgentResponseFormatter:

    def format_response(
        self,
        answer: str,
        conversation_id: str | None = None,
        model: str | None = None,
        sources: list[dict[str, Any]] | None = None,
        grounded: bool = False,
        status: str = "completed",
        task: str = "chat",
        verification: dict[str, Any] | None = None,
        tool_results: Any = None,
    ):
        source_list = sources or []

        citations = citation_formatter.format_sources(
            source_list
        )

        return {
            "conversation_id": conversation_id,
            "answer": answer or "",
            "model": model,
            "task": task,
            "status": status,
            "grounded": grounded,
            "sources": source_list,
            "citations": citations,
            "verification": verification or {
                "verified": False,
                "status": "not_performed",
            },
            "tool_results": tool_results or [],
        }


agent_response_formatter = AgentResponseFormatter()
