import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.api import api_router
from app.core.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Chat API",
    description="API for chat functionality with RAG support",
    version="1.0.0",
)

# CORS configuration — include known demo frontends and the Render host itself
origins = [
    "http://localhost:3000",  # Local development
    "http://localhost:5173",  # Vite default
    "https://chatgenius-nu.vercel.app",  # Vercel production
    "https://chatgenius-git-main-dangilles.vercel.app",  # Vercel preview
    "https://chatgenius-dangilles.vercel.app",  # Vercel custom domain
    "https://gauntlet-ai.onrender.com",  # Render web service
    "https://audacity88.github.io",  # GitHub Pages demo
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

app.include_router(api_router, prefix="/api")


def _health_payload() -> dict:
    missing = settings.missing_required_settings
    if missing:
        return {
            "status": "degraded",
            "configured": False,
            "missing_env": missing,
            "detail": (
                "Process is up, but required environment variables are missing. "
                "Configure them in the Render dashboard and redeploy."
            ),
        }
    return {
        "status": "healthy",
        "configured": True,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/")
async def root():
    """Human-friendly landing for the Render URL; always returns 200 when up."""
    payload = _health_payload()
    payload["service"] = "ChatGenius API"
    payload["docs"] = "/docs"
    payload["health"] = "/health"
    return payload


@app.get("/health")
async def health():
    """Liveness for Render healthCheckPath. Always 200 if the process is up.

    Dependency problems are reported in the body as degraded status so Render
    keeps the instance alive and can recover after env/dashboard fixes, instead
    of crash-looping on startup.
    """
    return _health_payload()


@app.on_event("startup")
async def startup_event():
    """Log routes, CORS, and configuration status on startup."""
    logger.info("Application starting up...")
    missing = settings.missing_required_settings
    if missing:
        logger.error(
            "DEGRADED STARTUP: missing env vars: %s", ", ".join(missing)
        )
    else:
        logger.info("Configuration looks complete for environment=%s", settings.ENVIRONMENT)

    logger.info("Registered routes:")
    for route in app.routes:
        methods = getattr(route, "methods", None)
        logger.info("Route: %s %s", getattr(route, "path", route), methods)

    logger.info("CORS allow_origins: %s", origins)
    logger.info("Application startup complete")
