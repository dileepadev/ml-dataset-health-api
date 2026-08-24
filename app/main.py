"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import storage
from app.config import settings
from app.routers import datasets, docs, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Prepare the report store before the service accepts traffic."""
    storage.init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "Profile CSV and JSON datasets and generate a machine-readable "
        "data quality and ML readiness report."
    ),
    version=settings.version,
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
)


app.include_router(docs.router)
app.include_router(health.router)
app.include_router(datasets.router)
