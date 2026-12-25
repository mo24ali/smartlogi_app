from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.modules.auth.models import UserRole
from app.modules.chatbot.schemas import ChatMessageRequest, ChatMessageResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"], dependencies=[Depends(require_roles(UserRole.GESTIONAIRE, UserRole.LIVREUR, UserRole.CLIENT_EXPEDITEUR))])


def get_chatbot_service(db: Session = Depends(get_db)) -> ChatbotService:
    return ChatbotService(db)


@router.post(
    "/message",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_200_OK,
)
def send_chat_message(
    payload: ChatMessageRequest,
    service: ChatbotService = Depends(get_chatbot_service),
) -> ChatMessageResponse:
    return service.ask(payload)
