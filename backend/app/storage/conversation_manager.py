from datetime import datetime, timezone

from app.storage.database import (
    create_conversation,
    delete_conversation,
    get_messages,
    list_conversations,
    save_message,
    get_connection,
)


class ConversationManager:

    def create(self, title="New Chat", model=None):
        conversation_id = create_conversation(
            title=title,
            model=model,
        )

        return {
            "id": conversation_id,
            "title": title,
            "model": model,
            "status": "created",
        }

    def list_all(self):
        return list_conversations()

    def get(self, conversation_id):
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,),
            ).fetchone()

        if row is None:
            return None

        conversation = dict(row)
        conversation["messages"] = get_messages(conversation_id)

        return conversation

    def add_message(self, conversation_id, role, content):
        if role not in {"user", "assistant", "system"}:
            raise ValueError("Unsupported message role.")

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        if not self.get(conversation_id):
            raise ValueError("Conversation not found.")

        message_id = save_message(
            conversation_id=conversation_id,
            role=role,
            content=content,
        )

        return {
            "id": message_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
        }

    def rename(self, conversation_id, new_title):
        if not new_title or not new_title.strip():
            raise ValueError("Conversation title cannot be empty.")

        with get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE conversations
                SET title = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    new_title.strip(),
                    datetime.now(timezone.utc).isoformat(),
                    conversation_id,
                ),
            )

        return cursor.rowcount > 0

    def delete(self, conversation_id):
        return delete_conversation(conversation_id)


conversation_manager = ConversationManager()
