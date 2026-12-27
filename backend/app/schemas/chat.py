from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict, Field


class ChatSessionCreate(BaseModel):
    title: Optional[str] = Field(default="Reflective Conversation", min_length=1, max_length=255)


class ChatSessionRename(BaseModel):
    title: str = Field(min_length=1, max_length=255)


class ChatMessageIn(BaseModel):
    content: str = Field(min_length=1, max_length=3000)
    session_id: Optional[int] = None


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    role: str
    content: str
    risk_level: str
    is_crisis: bool
    created_at: datetime


class ChatSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    messages: List[ChatMessageOut] = []


class ChatResponsePayload(BaseModel):
    session_id: int
    user_message: ChatMessageOut
    companion_message: ChatMessageOut
    is_crisis: bool
    risk_level: str
    escalation: Optional[Dict[str, Any]] = None
