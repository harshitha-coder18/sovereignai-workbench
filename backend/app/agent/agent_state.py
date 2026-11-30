from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    # User request
    question: str
    conversation_id: str
    user_id: str

    # Conversation context
    conversation_history: list[dict[str, Any]]

    # Model selection
    model: str
    task: str

    # Document retrieval
    retrieved_documents: list[dict[str, Any]]
    document_context: str
    sources: list[dict[str, Any]]

    # Agent planning
    plan: list[str]
    current_step: str

    # Tool execution
    tool_name: str
    tool_input: dict[str, Any]
    tool_results: list[dict[str, Any]]
    calculation_expression: str

    # Execution control
    next_action: str
    errors: list[str]
    retry_count: int

    # Final response
    final_answer: str
    grounded: bool
    status: str
