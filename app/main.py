# app/main.py
from fastapi import FastAPI

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import get_logger, setup_logging
from app.modules.zones.router import router as zones_router
from app.modules.clients.router import router as clients_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.colis.router import router as colis_router

setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.APP_DEBUG,
    version="0.1.0",
)
app.include_router(zones_router)
app.include_router(clients_router)
app.include_router(livreurs_router)
app.include_router(colis_router)

register_exception_handlers(app)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.APP_NAME}


@app.on_event("startup")
def on_startup() -> None:
    logger.info("Demarrage de %s (%s)", settings.APP_NAME, settings.APP_ENV)




