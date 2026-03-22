"""Homepage routes."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from config import config

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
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
