from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChatSessionCreate(BaseModel):
    title: Optional[str] = Field(default="Reflective Conversation", min_length=1, max_length=255)

    @field_validator("title")
    @classmethod
    def validate_title_not_blank(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("Session title must not be blank.")
        return stripped


class ChatSessionRename(BaseModel):
    title: str = Field(min_length=1, max_length=255)

    @field_validator("title")
    @classmethod
    def validate_title_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Session title must not be blank.")
        return stripped


class ChatMessageIn(BaseModel):
    content: str = Field(min_length=1, max_length=3000)
    session_id: Optional[int] = None

    @field_validator("content")
    @classmethod
    def validate_content_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Message content must not be blank.")
        return value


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
