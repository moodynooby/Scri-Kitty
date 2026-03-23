"""Dependency injection for FastAPI app."""

from fastapi import Request
from fastapi.templating import Jinja2Templates


async def get_templates_dep(request: Request) -> Jinja2Templates:
    """Get templates from app state."""
    return request.app.state.templates
