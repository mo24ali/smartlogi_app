from app.modules.auth.models import Utilisateur
from app.modules.auth.schemas import UserMeResponse


def to_user_me_response(user: Utilisateur) -> UserMeResponse:
    return UserMeResponse.model_validate(user)
