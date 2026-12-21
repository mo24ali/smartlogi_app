from typing import Any

from app.modules.chatbot.schemas import ChatMessageResponse


def to_chat_response(
    raw_payload: dict[str, Any],
    fallback_session_id: str | None = None,
) -> ChatMessageResponse:
    reply = (
        raw_payload.get("reply")
        or raw_payload.get("response")
        or raw_payload.get("message")
        or raw_payload.get("answer")
        or ""
    )
    if not isinstance(reply, str) or not reply.strip():
        reply = "Reponse recue du service Serviq sans contenu textuel."

    session_id = raw_payload.get("session_id") or fallback_session_id
    reserved_keys = {"reply", "response", "message", "answer", "session_id"}
    extra_meta = {k: v for k, v in raw_payload.items() if k not in reserved_keys}

    return ChatMessageResponse(
        reply=reply.strip(),
        session_id=str(session_id) if session_id is not None else None,
        provider="serviq",
        metadata=extra_meta,
    )