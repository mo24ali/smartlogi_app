from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict
from app.modules.auth.models import UserRole


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    nom: str
    prenom: str
    telephone: str
    adresse: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserMeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
    livreur_id: int | None = None
    client_expediteur_id: int | None = None
