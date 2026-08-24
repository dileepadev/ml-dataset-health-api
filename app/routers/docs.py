"""Documentation endpoints."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference

router = APIRouter(include_in_schema=False)


@router.get("/")
async def root() -> HTMLResponse:
    """Point visitors to the API documentation."""
    return HTMLResponse('<a href="/docs">Open API documentation</a>')


@router.get("/docs")
async def scalar_html(request: Request):
    """Serve the Scalar API reference."""
    return get_scalar_api_reference(
        title=request.app.title, openapi_url=request.app.openapi_url
    )
