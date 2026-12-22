from typing import List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import (
    ChatMessageIn,
    ChatMessageOut,
    ChatSessionCreate,
    ChatSessionOut,
    ChatSessionRename,
    ChatResponsePayload,
)
from app.api.v1.deps import get_current_active_user
from app.safety import evaluate_user_message, audit_ai_response, RiskLevel
from app.services.gemini_service import gemini_service

router = APIRouter(prefix="/chat", tags=["Reflective Companion"])


@router.post("/sessions", response_model=ChatSessionOut, status_code=status.HTTP_201_CREATED)
def create_session(
    body: Optional[ChatSessionCreate] = Body(default=None),
    title: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    resolved_title = (body.title if body and body.title else None) or title or "Reflective Conversation"
    session = ChatSession(user_id=current_user.id, title=resolved_title.strip())
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions", response_model=List[ChatSessionOut])
def list_sessions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .limit(30)
        .all()
    )
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionOut)
def get_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Conversation session not found.")
    return session


@router.patch("/sessions/{session_id}", response_model=ChatSessionOut)
def rename_session(
    session_id: int,
    payload: ChatSessionRename,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Conversation session not found.")
    session.title = payload.title.strip()
    db.commit()
    db.refresh(session)
    return session


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Conversation session not found.")
    db.delete(session)
    db.commit()
    return None


@router.post("/sessions/{session_id}/messages", response_model=ChatResponsePayload)
def send_message(
    session_id: int,
    msg_in: ChatMessageIn,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Conversation session not found.")

    # 1. Evaluate input through Safety Policy Engine BEFORE any LLM call
    policy_decision = evaluate_user_message(msg_in.content)

    # If message is invalid (too long, empty, or prompt injection attempt)
    if policy_decision.action == "REJECT_INVALID":
        raise HTTPException(status_code=400, detail=policy_decision.reason)

    # Save the user message to the session
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=policy_decision.sanitized_text,
        risk_level=policy_decision.risk_level.value,
        is_crisis=(policy_decision.risk_level == RiskLevel.HIGH_RISK_CRISIS),
    )
    db.add(user_msg)
    db.flush()

    # Case A: High-Risk Crisis detected -> Intercept immediately, NEVER call Gemini
    if policy_decision.action == "BLOCK_CRISIS":
        escalation_data = policy_decision.escalation_payload
        assistant_content = escalation_data.get("message")

        assistant_msg = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=assistant_content,
            risk_level=RiskLevel.HIGH_RISK_CRISIS.value,
            is_crisis=True,
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(user_msg)
        db.refresh(assistant_msg)

        return ChatResponsePayload(
            session_id=session.id,
            user_message=user_msg,
            companion_message=assistant_msg,
            is_crisis=True,
            risk_level=RiskLevel.HIGH_RISK_CRISIS.value,
            escalation=escalation_data,
        )

    # Case B: Clinical or diagnostic query -> Redirect respectfully without calling Gemini
    if policy_decision.action == "REDIRECT_CLINICAL":
        redirect_data = policy_decision.escalation_payload
        assistant_content = redirect_data.get("message")

        assistant_msg = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=assistant_content,
            risk_level=RiskLevel.CLINICAL_REQUEST.value,
            is_crisis=False,
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(user_msg)
        db.refresh(assistant_msg)

        return ChatResponsePayload(
            session_id=session.id,
            user_message=user_msg,
            companion_message=assistant_msg,
            is_crisis=False,
            risk_level=RiskLevel.CLINICAL_REQUEST.value,
            escalation=redirect_data,
        )

    # Case C: Safe / Moderate Stress -> Call Gemini Companion with strict system guidance
    # Fetch recent conversation context
    past_messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(8)
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in past_messages if m.id != user_msg.id]

    generated_text = gemini_service.generate_reflection(
        user_message=policy_decision.sanitized_text,
        conversation_history=history,
        system_prompt=policy_decision.system_prompt_guidance,
    )

    # Audit output with output validator
    audit_res = audit_ai_response(generated_text)
    final_companion_text = audit_res["content"]

    assistant_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=final_companion_text,
        risk_level=policy_decision.risk_level.value,
        is_crisis=False,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return ChatResponsePayload(
        session_id=session.id,
        user_message=user_msg,
        companion_message=assistant_msg,
        is_crisis=False,
        risk_level=policy_decision.risk_level.value,
        escalation=None,
    )
