"""Noise generator routes for newspaper grain texture."""

import os
import tempfile
import uuid
from pathlib import Path
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates

from services.newspaper_noise.generate_noise import generate_noise_texture

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Output directory for generated noise
OUTPUT_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "noise-outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/", response_class=HTMLResponse)
async def noise_gen_page(request: Request):
    """Render the noise generator page."""
    return templates.TemplateResponse(
        "tools/noise_gen.html",
        {
            "request": request,
            "app_name": "Scri-Kitty",
            "page_title": "Noise Generator",
        },
    )


@router.post("/api/generate")
async def generate_noise(width: int = 150, height: int = 150, quality: int = 60):
    """Generate newspaper grain/noise texture."""
    try:
        unique_id = str(uuid.uuid4())[:8]
        output_path = OUTPUT_DIR / f"{unique_id}_noise.webp"

        # Generate the noise texture
        result = generate_noise_texture(
            width=width,
            height=height,
            quality=quality,
            output_path=str(output_path),
        )

        if result['success']:
            return {
                'success': True,
                'message': 'Noise texture generated',
                'output_url': f"/tools/noise-gen/download/{output_path.name}",
                'size': result['size'],
            }
        else:
            return {
                'success': False,
                'message': result.get('error', 'Generation failed'),
            }

    except Exception as e:
        return {'success': False, 'message': str(e)}


@router.get("/download/{filename}")
async def download_noise(filename: str):
    """Download generated noise texture."""
    filepath = OUTPUT_DIR / filename

    if not filepath.exists():
        return {'error': 'File not found'}

    return FileResponse(filepath, media_type="image/webp", filename=filename)
