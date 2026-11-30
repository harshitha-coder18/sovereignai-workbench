from app.agent.agent_graph import run_agent
from app.agent.memory_manager import agent_memory_manager
from app.agent.response_formatter import agent_response_formatter
from app.verification.answer_verifier import answer_verifier


class AgentService:

    async def process_message(
        self,
        question: str,
        conversation_id: str,
        model: str | None = None,
    ):
        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not conversation_id:
            raise ValueError("Conversation ID is required.")

        # Step 1: Retrieve previous conversation messages.
        history = agent_memory_manager.get_conversation_history(
            conversation_id=conversation_id,
            limit=20,
        )

        # Step 2: Execute the LangGraph agent.
        state = await run_agent(
            question=question.strip(),
            conversation_id=conversation_id,
            conversation_history=history,
            model=model,
        )

        answer = state.get("final_answer", "")
        sources = state.get("sources", [])

        # Step 3: Verify document-based answers.
        task = state.get("task", "chat")

        if task == "document_qa":
            verification = answer_verifier.verify(
                answer=answer,
                sources=sources,
            )
        else:
            verification = {
                "verified": False,
                "status": "not_applicable",
                "reason": "Document verification was not required.",
            }

        # Step 4: Standardize the response.
        return agent_response_formatter.format_response(
            answer=answer,
            conversation_id=conversation_id,
            model=model,
            sources=sources,
            grounded=state.get("grounded", False),
            status=state.get("status", "completed"),
            task=task,
            verification=verification,
            tool_results=state.get("tool_results", []),
        )


agent_service = AgentService()
