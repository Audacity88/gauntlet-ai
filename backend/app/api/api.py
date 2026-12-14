from fastapi import APIRouter
import logging
from app.api.endpoints import files, messages, chat
from app.core.config import settings

logger = logging.getLogger(__name__)

api_router = APIRouter()

@api_router.get("/health")
async def health_check():
    missing = settings.missing_required_settings
    if missing:
        return {
            "status": "degraded",
            "configured": False,
            "missing_env": missing,
        }
    return {"status": "healthy", "configured": True}

# Log available routes
logger.info("Registering API routes:")
for route in chat.router.routes:
    logger.info(f"Chat route: {route.path} [{route.methods}]")

api_router.include_router(files.router, prefix="/files", tags=["files"])
api_router.include_router(messages.router, prefix="/messages", tags=["messages"])
api_router.include_router(
    chat.router,
    prefix="/chat",
    tags=["chat"]
) 