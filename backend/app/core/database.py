from typing import Optional
from supabase import Client, create_client
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

_client: Optional[Client] = None


def get_db() -> Client:
    """Get a Supabase client instance.

    Creates the client lazily. Connection/query failures are logged but do not
    crash process startup — callers get a usable client or a clear runtime error.
    """
    global _client

    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_KEY:
        logger.error(
            "Supabase is not configured (SUPABASE_URL / SUPABASE_SERVICE_KEY missing). "
            "Set these environment variables on the host."
        )
        raise RuntimeError(
            "Supabase is not configured. Set SUPABASE_URL and SUPABASE_SERVICE_KEY."
        )

    if _client is not None:
        return _client

    try:
        logger.info(
            "Initializing Supabase client with URL: %s", settings.SUPABASE_URL
        )
        logger.info(
            "Using service key: %s...", settings.SUPABASE_SERVICE_KEY[:8]
        )
        client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)

        # Best-effort connectivity check — do not abort client creation if the
        # project is paused or temporarily unreachable (common on free tiers).
        try:
            client.from_("profiles").select("count").limit(1).execute()
            logger.info("Successfully queried profiles table")
            client.from_("messages").select("count").limit(1).execute()
            logger.info("Successfully queried messages table")
        except Exception as e:
            logger.error(
                "Database connectivity check failed (project may be paused or "
                "unreachable). Continuing with client; requests may fail until "
                "the dependency recovers. error=%s: %s",
                type(e).__name__,
                e,
            )

        _client = client
        return client
    except Exception as e:
        logger.error("Error initializing Supabase client")
        logger.error("Error type: %s", type(e).__name__)
        logger.error("Error message: %s", e)
        logger.exception(e)
        raise
