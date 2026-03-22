"""Main FastAPI application entry point."""

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager

from config import config
from routes import home, depixelize, ppt_to_pdf, noise_gen


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print(f"🚀 Starting {config.app_name} on http://{config.host}:{config.port}")
    print(f"📦 Available tools: {[t.name for t in config.tools if t.enabled]}")
    yield
    # Shutdown
    print(f"👋 Shutting down {config.app_name}")


app = FastAPI(
    title=config.app_name,
    description="Unified homepage for Scri-Kitty tools",
    version="0.1.0",
    lifespan=lifespan,
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(home.router)
app.include_router(ppt_to_pdf.router, prefix="/tools/ppt-to-pdf", tags=["ppt-to-pdf"])
app.include_router(depixelize.router, prefix="/tools/depixelize", tags=["depixelize"])
app.include_router(noise_gen.router, prefix="/tools/noise-gen", tags=["noise-gen"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "app": config.app_name}
