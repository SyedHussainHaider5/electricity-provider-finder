from fastapi import FastAPI

from app.api.routes import providers
from app.core.config import get_settings


def create_application() -> FastAPI:
    """Create and configure the FastAPI application."""

    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="API for fetching US electricity providers by ZIP code.",
    )

    app.include_router(providers.router)

    @app.get("/health", tags=["health"])
    async def health_check() -> dict[str, str]:
        """Simple health check endpoint."""

        return {"status": "ok"}

    return app


app = create_application()

