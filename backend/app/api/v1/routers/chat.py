from typing import List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_active_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatMessageIn,
    ChatResponsePayload,
    ChatSessionCreate,
    ChatSessionOut,
    ChatSessionRename,
)
from app.services import chat_service
from app.services.chat_service import (
    DEFAULT_LIST_LIMIT,
    InvalidChatMessageError,
    MAX_LIST_LIMIT,
    NotFoundError,
)

router = APIRouter(prefix="/chat", tags=["Reflective Companion"])


@router.post("/sessions", response_model=ChatSessionOut, status_code=status.HTTP_201_CREATED)
def create_session(
    body: Optional[ChatSessionCreate] = Body(default=None),
    title: Optional[str] = Query(default=None, min_length=1, max_length=255),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    resolved_title = (body.title if body and body.title else None) or title
    return chat_service.create_session(db, current_user.id, resolved_title)


@router.get("/sessions", response_model=List[ChatSessionOut])
def list_sessions(
    limit: int = Query(default=DEFAULT_LIST_LIMIT, ge=1, le=MAX_LIST_LIMIT),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return chat_service.list_sessions(db, current_user.id, limit=limit, offset=offset)


@router.get("/sessions/{session_id}", response_model=ChatSessionOut)
def get_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    try:
        return chat_service.get_owned_session(db, current_user.id, session_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.patch("/sessions/{session_id}", response_model=ChatSessionOut)
def rename_session(
    session_id: int,
    payload: ChatSessionRename,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    try:
        return chat_service.rename_session(db, current_user.id, session_id, payload.title)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    try:
        chat_service.delete_session(db, current_user.id, session_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    return None


@router.post("/sessions/{session_id}/messages", response_model=ChatResponsePayload)
def send_message(
    session_id: int,
    msg_in: ChatMessageIn,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    try:
        return chat_service.send_message(db, current_user.id, session_id, msg_in.content)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except InvalidChatMessageError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
