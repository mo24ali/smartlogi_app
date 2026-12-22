from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.modules.auth._mapper import to_user_me_response
from app.modules.auth.models import Utilisateur
from app.modules.auth.schemas import LoginRequest, RegisterRequest, TokenResponse, UserMeResponse
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserMeResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = AuthService(db).register_expediteur(payload)
    return to_user_me_response(user)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    return AuthService(db).login(payload)


@router.get("/me", response_model=UserMeResponse)
def me(current_user: Utilisateur = Depends(get_current_user)):
    return to_user_me_response(current_user)
