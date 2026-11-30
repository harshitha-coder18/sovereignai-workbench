from app.storage.database import get_messages


class AgentMemoryManager:

    def get_conversation_history(
        self,
        conversation_id: str,
        limit: int = 20,
    ):
        if not conversation_id:
            raise ValueError("Conversation ID is required.")

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        messages = get_messages(conversation_id)

        recent_messages = messages[-limit:]

        return [
            {
                "role": message["role"],
                "content": message["content"],
            }
            for message in recent_messages
            if message["role"] in {"user", "assistant"}
        ]

    def build_model_context(
        self,
        conversation_id: str,
        current_message: str,
        limit: int = 20,
    ):
        if not current_message or not current_message.strip():
            raise ValueError("Current message cannot be empty.")

        history = self.get_conversation_history(
            conversation_id=conversation_id,
            limit=limit,
        )

        if (
            history
            and history[-1]["role"] == "user"
            and history[-1]["content"] == current_message
        ):
            history = history[:-1]

        history.append({
            "role": "user",
            "content": current_message,
        })

        return history

    def clear_context(self, conversation_id: str):
        if not conversation_id:
            raise ValueError("Conversation ID is required.")

        return {
            "conversation_id": conversation_id,
            "message": (
                "No messages were deleted. "
                "Conversation history remains permanently stored."
            ),
        }


agent_memory_manager = AgentMemoryManager()
