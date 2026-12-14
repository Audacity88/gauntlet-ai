from supabase import create_client, Client
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def get_supabase_client() -> Client:
    """Get a configured Supabase client."""
    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_KEY:
        logger.error(
            "Failed to create Supabase client: SUPABASE_URL / SUPABASE_SERVICE_KEY not set"
        )
        raise RuntimeError(
            "Supabase is not configured. Set SUPABASE_URL and SUPABASE_SERVICE_KEY."
        )
    try:
        client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
        logger.info("Creating Supabase client with URL: %s", settings.SUPABASE_URL)
        return client
    except Exception as e:
        logger.error("Failed to create Supabase client: %s", e)
        logger.exception(e)
        raise
