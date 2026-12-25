# app/main.py
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import Depends, FastAPI

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import get_logger, setup_logging
from app.modules.zones.router import router as zones_router
from app.modules.clients.router import router as clients_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.colis.router import router as colis_router, public_router as public_colis_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.auth.router import router as auth_router
from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.exceptions import AppException
from app.core.dependencies import require_roles
from app.modules.auth.models import UserRole

setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    logger.info("Demarrage de %s (%s)", settings.APP_NAME, settings.APP_ENV)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.APP_DEBUG,
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(zones_router)
app.include_router(clients_router)
app.include_router(livreurs_router)
app.include_router(colis_router)
app.include_router(public_colis_router)
app.include_router(chatbot_router)
app.include_router(auth_router)
register_exception_handlers(app)


@app.get("/health", tags=["Health"], dependencies=[Depends(require_roles(UserRole.GESTIONAIRE))])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.APP_NAME}


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message, "details": None}},
    )
