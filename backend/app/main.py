from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from worldwise_core.models.database import Base
from worldwise_core.data.seed import seed_database

from app.config import get_settings
from app.routes import countries, ai

# Create engine and sessionmaker at module level
settings = get_settings()
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """Dependency that provides a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan - initialize and seed database on startup."""
    # Create tables
    Base.metadata.create_all(bind=engine)

    # Seed database
    with SessionLocal() as session:
        count = seed_database(session)
        if count > 0:
            print(f"Seeded database with {count} countries")

    yield

    # Cleanup (if needed)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="WorldWise API",
        description="API for learning about countries of the world",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Override get_db dependency in routers
    app.dependency_overrides[countries.get_db] = get_db
    app.dependency_overrides[ai.get_db] = get_db

    # Include routers
    app.include_router(countries.router, prefix=settings.api_prefix)
    app.include_router(ai.router, prefix=settings.api_prefix)

    @app.get("/")
    def root() -> dict:
        """Root endpoint returning API info."""
        return {
            "name": "WorldWise API",
            "version": "0.1.0",
            "description": "API for learning about countries of the world",
        }

    return app


# Create the app instance
app = create_app()
