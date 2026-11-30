from app.storage.database import (
    create_conversation,
    list_conversations,
    save_message,
)
from app.agent.agent_service import agent_service


class ChatService:

    async def send_message(
        self,
        message: str,
        conversation_id: str | None = None,
        model: str | None = None,
    ):
        if not message or not message.strip():
            raise ValueError("Message cannot be empty.")

        # Step 1: Create or validate the conversation.
        if conversation_id is None:
            conversation_id = create_conversation(
                title=message.strip()[:60] or "New Chat",
                model=model,
            )
        else:
            conversations = list_conversations()

            exists = any(
                item["id"] == conversation_id
                for item in conversations
            )

            if not exists:
                raise ValueError("Conversation not found.")

        # Step 2: Process the message using the agent.
        # The current message is saved after processing so it is
        # not accidentally duplicated in the model conversation history.
        response = await agent_service.process_message(
            question=message.strip(),
            conversation_id=conversation_id,
            model=model,
        )

        # Step 3: Save both messages permanently.
        save_message(
            conversation_id,
            "user",
            message.strip(),
        )

        save_message(
            conversation_id,
            "assistant",
            response["answer"],
        )

        # Step 4: Return the standardized response.
        response["conversation_id"] = conversation_id

        return response


chat_service = ChatService()
