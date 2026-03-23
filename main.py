"""Main FastAPI application entry point."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

from config import config
from routes import home, depixelize, ppt_to_pdf, noise_gen
from services.file_cleanup import cleanup_all_files


# Global templates instance (shared across all routes)
templates = Jinja2Templates(directory="templates")


def get_templates() -> Jinja2Templates:
    """Dependency to get templates instance."""
    return templates


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print(f"🚀 Starting {config.app_name} on http://{config.host}:{config.port}")
    print(f"📦 Available tools: {[t.name for t in config.tools if t.enabled]}")
    
    # Store templates in app state for access via request
    app.state.templates = templates
    
    # Start background cleanup task (runs every hour)
    cleanup_task = asyncio.create_task(periodic_cleanup())
    
    yield
    
    # Shutdown
    print(f"👋 Shutting down {config.app_name}")
    
    # Cancel cleanup task
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass
    
    # Clean up all temporary files on shutdown
    print("🧹 Cleaning up temporary files...")
    result = cleanup_all_files()
    print(f"   Deleted {result['deleted_count']} files ({result['deleted_size_formatted']})")


async def periodic_cleanup():
    """Periodically clean up old temporary files."""
    while True:
        try:
            await asyncio.sleep(3600)  # Run every hour
            from services.file_cleanup import cleanup_old_files
            result = cleanup_old_files()
            if result['deleted_count'] > 0:
                print(f"🧹 Cleanup: Deleted {result['deleted_count']} files ({result['deleted_size_formatted']})")
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"Cleanup error: {e}")


app = FastAPI(
    title=config.app_name,
    description="Unified homepage for Scri-Kitty tools",
    version="0.1.0",
    lifespan=lifespan,
)


# Dependency injection for templates is in dependencies.py

# Mount static files with caching
app.mount("/static", StaticFiles(directory="static", html=True), name="static")


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses."""
    response = await call_next(request)
    
    # Prevent clickjacking
    response.headers["X-Frame-Options"] = "DENY"
    # Prevent MIME type sniffing
    response.headers["X-Content-Type-Options"] = "nosniff"
    # Basic CSP for localhost
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data: blob:"
    # Enable XSS filtering (legacy but harmless)
    response.headers["X-XSS-Protection"] = "1; mode=block"
    # Cache headers for static files
    if request.url.path.startswith("/static"):
        response.headers["Cache-Control"] = "public, max-age=86400"
    
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests for audit purposes."""
    import time
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {request.method} {request.url.path} - {response.status_code} ({duration:.3f}s)")
    
    return response


# Include routers
app.include_router(home.router)
app.include_router(ppt_to_pdf.router, prefix="/tools/ppt-to-pdf", tags=["ppt-to-pdf"])
app.include_router(depixelize.router, prefix="/tools/depixelize", tags=["depixelize"])
app.include_router(noise_gen.router, prefix="/tools/noise-gen", tags=["noise-gen"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "app": config.app_name}
