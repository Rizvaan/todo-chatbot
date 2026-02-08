from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from uuid import UUID
import logging
from ..agents.todo_agent import todo_agent
from ..models.conversation import Conversation, ConversationCreate
from ..models.message import Message, MessageCreate
from ..database.session import get_session
from sqlmodel import Session, select
from datetime import datetime
import uuid
from ..security.utils import sanitize_input, is_safe_content

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# Pydantic models for request/response
class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str


class ToolCallResult(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    result: Dict[str, Any]


class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    tool_calls: List[ToolCallResult]


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(
    user_id: str,
    request: ChatRequest,
    session: Session = Depends(get_session)
):
    """
    Chat endpoint for the AI-powered todo chatbot.

    Args:
        user_id: The ID of the user (extracted from path)
        request: The chat request containing message and optional conversation_id
        session: Database session

    Returns:
        ChatResponse containing the AI response and any tool calls made
    """
    logger.info(f"Received chat request for user {user_id}")

    try:
        # Validate user_id
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user_id format")

        # Verify that the user exists in the database
        from ..models.user import User
        user_exists = session.exec(select(User).where(User.id == user_uuid)).first()
        if not user_exists:
            raise HTTPException(status_code=401, detail="Unauthorized: User does not exist")

        # Sanitize and validate the message content
        sanitized_message = sanitize_input(request.message)
        if not is_safe_content(sanitized_message):
            raise HTTPException(status_code=400, detail="Message contains unsafe content")

        # Update the request with sanitized message
        request.message = sanitized_message

        # Get or create conversation
        conversation_id = request.conversation_id
        conversation: Conversation = None

        if conversation_id:
            # Try to get existing conversation
            try:
                conv_uuid = uuid.UUID(conversation_id)
                conversation = session.exec(
                    select(Conversation).where(
                        Conversation.id == conv_uuid,
                        Conversation.user_id == user_uuid
                    )
                ).first()

                if not conversation:
                    logger.warning(f"Conversation {conversation_id} not found for user {user_id}, creating new")
                    conversation_id = None
            except ValueError:
                logger.warning(f"Invalid conversation_id format: {conversation_id}, creating new")
                conversation_id = None

        # Create new conversation if needed
        if not conversation:
            conversation_create = ConversationCreate(
                title=request.message[:100] if len(request.message) > 100 else request.message
            )
            conversation = Conversation.model_validate(
                conversation_create.model_dump(),
                update={"user_id": user_uuid}
            )
            session.add(conversation)
            session.commit()
            session.refresh(conversation)

        # Store user message
        user_message = Message(
            role="user",
            content=request.message,
            conversation_id=conversation.id
        )
        session.add(user_message)

        # Get conversation history for context
        conversation_history = session.exec(
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.created_at)
        ).all()

        # Prepare history for the agent (excluding the current message)
        history_for_agent = []
        for msg in conversation_history:
            if msg.id != user_message.id:  # Don't include the current message
                history_for_agent.append({
                    "role": msg.role,
                    "content": msg.content
                })

        # Process the message with the AI agent
        result = todo_agent.process_message(
            user_id=user_id,
            message=request.message,
            conversation_history=history_for_agent
        )

        # Store assistant response
        assistant_message = Message(
            role="assistant",
            content=result.get("response", ""),
            conversation_id=conversation.id,
            tool_calls=result.get("tool_calls", [])
        )
        session.add(assistant_message)

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        session.add(conversation)

        session.commit()

        # Format the response
        tool_calls_formatted = []
        for tool_call in result.get("tool_calls", []):
            tool_calls_formatted.append(
                ToolCallResult(
                    tool_name=tool_call.get("name", ""),
                    arguments=tool_call.get("arguments", {}),
                    result=tool_call.get("result", {})
                )
            )

        response = ChatResponse(
            conversation_id=str(conversation.id),
            response=result.get("response", ""),
            tool_calls=tool_calls_formatted
        )

        logger.info(f"Returning chat response for conversation {conversation.id}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{user_id}/conversations", response_model=List[Dict[str, Any]])
async def get_user_conversations(
    user_id: str,
    session: Session = Depends(get_session)
):
    """
    Get all conversations for a user.

    Args:
        user_id: The ID of the user
        session: Database session

    Returns:
        List of conversation summaries
    """
    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id format")

    # Verify that the user exists in the database
    from ..models.user import User
    user_exists = session.exec(select(User).where(User.id == user_uuid)).first()
    if not user_exists:
        raise HTTPException(status_code=401, detail="Unauthorized: User does not exist")

    conversations = session.exec(
        select(Conversation)
        .where(Conversation.user_id == user_uuid)
        .order_by(Conversation.updated_at.desc())
    ).all()

    result = []
    for conv in conversations:
        # Get message count for the conversation
        message_count = session.exec(
            select(Message)
            .where(Message.conversation_id == conv.id)
        ).count()

        result.append({
            "id": str(conv.id),
            "title": conv.title,
            "created_at": conv.created_at,
            "updated_at": conv.updated_at,
            "message_count": message_count
        })

    return result


@router.get("/{user_id}/conversations/{conversation_id}", response_model=Dict[str, Any])
async def get_conversation_messages(
    user_id: str,
    conversation_id: str,
    session: Session = Depends(get_session)
):
    """
    Get all messages for a specific conversation.

    Args:
        user_id: The ID of the user
        conversation_id: The ID of the conversation
        session: Database session

    Returns:
        Conversation details with all messages
    """
    try:
        user_uuid = uuid.UUID(user_id)
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id or conversation_id format")

    # Verify that the user exists in the database
    from ..models.user import User
    user_exists = session.exec(select(User).where(User.id == user_uuid)).first()
    if not user_exists:
        raise HTTPException(status_code=401, detail="Unauthorized: User does not exist")

    # Verify that the conversation belongs to the user
    conversation = session.exec(
        select(Conversation)
        .where(
            Conversation.id == conv_uuid,
            Conversation.user_id == user_uuid
        )
    ).first()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Get all messages in the conversation
    messages = session.exec(
        select(Message)
        .where(Message.conversation_id == conv_uuid)
        .order_by(Message.created_at)
    ).all()

    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at,
        "messages": [
            {
                "id": str(msg.id),
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at,
                "tool_calls": msg.tool_calls
            }
            for msg in messages
        ]
    }