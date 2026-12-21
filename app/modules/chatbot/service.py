from typing import Any

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.core.logging import get_logger
from app.modules.chatbot._mapper import to_chat_response
from app.modules.chatbot.client import ServiqClient
from app.modules.chatbot.schemas import ChatMessageRequest, ChatMessageResponse
from app.modules.colis.repository import ColisRepository

logger = get_logger(__name__)


class ChatbotService:
    def __init__(
        self,
        db: Session,
        client: ServiqClient | None = None,
    ) -> None:
        self.colis_repo = ColisRepository(db)
        self.client = client or ServiqClient()

    def ask(self, payload: ChatMessageRequest) -> ChatMessageResponse:
        outbound_payload: dict[str, Any] = {
            "message": payload.message.strip(),
        }
        if payload.session_id:
            outbound_payload["session_id"] = payload.session_id.strip()

        merged_context: dict[str, Any] = dict(payload.context or {})
        if payload.colis_id is not None:
            colis = self.colis_repo.get_by_id(payload.colis_id)
            if colis is None:
                raise NotFoundException(f"Colis {payload.colis_id} introuvable")
            merged_context["colis"] = {
                "id": colis.id,
                "statut": colis.statut.value,
                "priorite": colis.priorite.value,
                "villedestination": colis.villedestination,
                "idzone": colis.idzone,
                "idlivreur": colis.idlivreur,
            }

        if merged_context:
            outbound_payload["context"] = merged_context

        raw_response = self.client.send_message(outbound_payload)
        result = to_chat_response(
            raw_payload=raw_response,
            fallback_session_id=payload.session_id,
        )
        logger.info(
            "Requete chatbot Serviq traitee : colis_id=%s session_id=%s",
            payload.colis_id,
            result.session_id,
        )
        return result