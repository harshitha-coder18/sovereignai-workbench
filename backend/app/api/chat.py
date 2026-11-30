from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.storage.chat_service import chat_service
from app.storage.database import (
    create_conversation,
    list_conversations,
    get_messages,
    delete_conversation,
    get_connection,
)


router = APIRouter(
    prefix="/api/v1/chat",
    tags=["Chat"],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=20000)
    conversation_id: str | None = None
    model: str | None = Field(default=None, max_length=200)


class ConversationRequest(BaseModel):
    title: str = Field(default="New Chat", max_length=200)
    model: str | None = Field(default=None, max_length=200)


class RenameConversationRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)


@router.post("/send")
async def send_message(request: ChatRequest):
    try:
        return await chat_service.send_message(
            message=request.message,
            conversation_id=request.conversation_id,
            model=request.model,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to process your message.",
        ) from exc


@router.post("/conversations")
async def create_new_conversation(
    request: ConversationRequest,
):
    conversation_id = create_conversation(
        title=request.title,
        model=request.model,
    )

    return {
        "conversation_id": conversation_id,
        "title": request.title,
        "model": request.model,
        "status": "created",
    }


@router.get("/conversations")
async def get_conversations():
    return {
        "conversations": list_conversations()
    }


@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    conversations = list_conversations()

    conversation = next(
        (
            item for item in conversations
            if item["id"] == conversation_id
        ),
        None,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    return {
        "conversation": conversation,
        "messages": get_messages(conversation_id),
    }


@router.patch("/conversations/{conversation_id}")
async def rename_conversation(
    conversation_id: str,
    request: RenameConversationRequest,
):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE conversations
            SET title = ?, updated_at = datetime('now')
            WHERE id = ?
            """,
            (request.title.strip(), conversation_id),
        )

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    return {
        "conversation_id": conversation_id,
        "title": request.title.strip(),
        "status": "updated",
    }


@router.delete("/conversations/{conversation_id}")
async def remove_conversation(conversation_id: str):
    deleted = delete_conversation(conversation_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    return {
        "conversation_id": conversation_id,
        "status": "deleted",
    }
