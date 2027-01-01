from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.chat import ChatMessage, ChatSession
from app.safety import RiskLevel, audit_ai_response, evaluate_user_message
from app.schemas.chat import ChatResponsePayload
from app.services.gemini_service import gemini_service

SESSION_NOT_FOUND_MESSAGE = "Conversation session not found."
DEFAULT_SESSION_TITLE = "Reflective Conversation"
DEFAULT_LIST_LIMIT = 30
MAX_LIST_LIMIT = 50


class NotFoundError(LookupError):
    """Raised when a requested resource does not exist or belongs to another user."""


class InvalidChatMessageError(ValueError):
    """Raised when a chat message fails input or policy validation."""


def get_owned_session(db: Session, user_id: int, session_id: int) -> ChatSession:
    """
    Fetch a chat session owned by user_id.
    Raises the exact same NotFoundError whether the session does not exist
    or belongs to another user, so callers never leak session existence.
    """
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == user_id)
        .first()
    )
    if session is None:
        raise NotFoundError(SESSION_NOT_FOUND_MESSAGE)
    return session


def create_session(db: Session, user_id: int, title: Optional[str] = None) -> ChatSession:
    resolved_title = (title.strip() if title and title.strip() else None) or DEFAULT_SESSION_TITLE
    session = ChatSession(user_id=user_id, title=resolved_title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def list_sessions(
    db: Session,
    user_id: int,
    limit: int = DEFAULT_LIST_LIMIT,
    offset: int = 0,
) -> List[ChatSession]:
    safe_limit = max(1, min(limit, MAX_LIST_LIMIT))
    safe_offset = max(0, offset)
    return (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user_id)
        .order_by(ChatSession.updated_at.desc(), ChatSession.id.desc())
        .offset(safe_offset)
        .limit(safe_limit)
        .all()
    )


def rename_session(db: Session, user_id: int, session_id: int, title: str) -> ChatSession:
    session = get_owned_session(db, user_id, session_id)
    session.title = title.strip()
    db.commit()
    db.refresh(session)
    return session


def delete_session(db: Session, user_id: int, session_id: int) -> None:
    session = get_owned_session(db, user_id, session_id)
    db.delete(session)
    db.commit()


def send_message(db: Session, user_id: int, session_id: int, content: str) -> ChatResponsePayload:
    session = get_owned_session(db, user_id, session_id)

    # 1. Evaluate input through Safety Policy Engine BEFORE any LLM call
    policy_decision = evaluate_user_message(content)

    # If message is invalid (too long, empty, or prompt injection attempt)
    if policy_decision.action == "REJECT_INVALID":
        raise InvalidChatMessageError(policy_decision.reason)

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
