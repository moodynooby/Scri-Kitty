"""Homepage routes."""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from config import config
from dependencies import get_templates_dep

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def home(
    request: Request,
    templates: Jinja2Templates = Depends(get_templates_dep),
):
    """Render the homepage dashboard."""
    enabled_tools = [t for t in config.tools if t.enabled]
    return templates.TemplateResponse(
        "home.html",
        {
            "request": request,
            "app_name": config.app_name,
            "tools": enabled_tools,
        },
    )
