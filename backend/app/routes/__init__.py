"""WorldWise Backend Routes."""

from app.routes.countries import router as countries_router
from app.routes.ai import router as ai_router

__all__ = ["countries_router", "ai_router"]
