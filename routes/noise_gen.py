"""Noise generator routes for newspaper grain texture."""

import os
import tempfile
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from PIL import Image
import numpy as np

from dependencies import get_templates_dep

router = APIRouter()

# Output directory for generated noise
OUTPUT_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "noise-outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Input validation limits
MIN_DIMENSION = 10
MAX_DIMENSION = 2000
MIN_QUALITY = 1
MAX_QUALITY = 100


def safe_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal attacks."""
    # Remove any path components
    name = Path(filename).name
    # Replace dangerous characters
    safe_name = "".join(c if c.isalnum() or c in '._-' else '_' for c in name)
    # Ensure it doesn't start with a dot (hidden files)
    if safe_name.startswith('.'):
        safe_name = '_' + safe_name
    return safe_name


def generate_noise_texture(width: int, height: int, quality: int, output_path: str) -> dict:
    """Generate a newspaper grain texture."""
    try:
        # Generate all pixels at once using NumPy
        pixels = np.random.randint(200, 256, size=(height, width), dtype=np.uint8)
        img = Image.fromarray(pixels, mode="L")
        img.save(output_path, "WEBP", quality=quality)
        size = os.path.getsize(output_path)

        return {
            'success': True,
            'size': size,
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
        }


@router.get("/", response_class=HTMLResponse)
async def noise_gen_page(
    request: Request,
    templates: Jinja2Templates = Depends(get_templates_dep),
):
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
async def generate_noise(
    width: int = Query(default=150, ge=MIN_DIMENSION, le=MAX_DIMENSION, description="Image width in pixels"),
    height: int = Query(default=150, ge=MIN_DIMENSION, le=MAX_DIMENSION, description="Image height in pixels"),
    quality: int = Query(default=60, ge=MIN_QUALITY, le=MAX_QUALITY, description="WebP quality (1-100)"),
):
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
