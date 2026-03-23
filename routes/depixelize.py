"""Depixelization tool routes."""

import asyncio
import os
import tempfile
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates

from dependencies import get_templates_dep

router = APIRouter()

# Base directory for absolute path resolution
BASE_DIR = Path(__file__).parent.parent

# Temporary storage for uploads
UPLOAD_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "depixelize-uploads"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "depixelize-outputs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# File size limit: 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

# Available search images for depixelization
SEARCH_IMAGES = [
    "debruinseq_notepad_Windows10_closeAndSpaced.png",
    "debruinseq_notepad_Windows10_close.png",
    "debruinseq_notepad_Windows10_spaced.png",
    "debruinseq_notepad_Windows7_close.png",
    "debruin_sublime_Linux_small.png",
]


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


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


@router.get("/", response_class=HTMLResponse)
async def depixelize_page(
    request: Request,
    templates: Jinja2Templates = Depends(get_templates_dep),
):
    """Render the depixelization tool page."""
    return templates.TemplateResponse(
        "tools/depixelize.html",
        {
            "request": request,
            "app_name": "Scri-Kitty",
            "page_title": "Depixelize",
        },
    )


@router.get("/api/search-images")
async def get_search_images():
    """Get list of available search images."""
    images = []
    search_dir = BASE_DIR / "services" / "Depixelization_poc" / "images" / "searchimages"
    
    for img_name in SEARCH_IMAGES:
        img_path = search_dir / img_name
        if img_path.exists():
            # Create a friendly display name
            display_name = img_name.replace("debruin", "").replace("debruinseq", "").replace("_", " ").replace(".png", "").strip()
            display_name = display_name.title()
            images.append({
                "filename": img_name,
                "display_name": display_name,
                "thumbnail_url": f"/tools/depixelize/thumbnail/{img_name}",
            })
    
    return {"success": True, "images": images}


@router.get("/thumbnail/{filename}")
async def get_thumbnail(filename: str):
    """Serve thumbnail of search image."""
    file_path = BASE_DIR / "services" / "Depixelization_poc" / "images" / "searchimages" / filename
    if file_path.exists():
        return FileResponse(file_path, media_type="image/png")
    return {"error": "Image not found"}


@router.post("/api/process")
async def process_depixelize(
    image: UploadFile = File(...),
):
    """Process an image for depixelization using all search images."""
    try:
        # Validate file type
        if not allowed_file(image.filename):
            return {
                "success": False,
                "message": f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
            }

        # Save uploaded image
        unique_id = str(uuid.uuid4())[:8]
        safe_name = safe_filename(image.filename)
        input_path = UPLOAD_DIR / f"{unique_id}_{safe_name}"

        content = await image.read()

        # Check file size
        if len(content) > MAX_FILE_SIZE:
            return {
                "success": False,
                "message": f"File too large. Maximum size: {MAX_FILE_SIZE // 1024 // 1024}MB",
            }

        input_path.write_bytes(content)

        # Find search image paths
        search_dir = BASE_DIR / "services" / "Depixelization_poc" / "images" / "searchimages"
        depix_script = BASE_DIR / "services" / "Depixelization_poc" / "depix.py"
        
        if not depix_script.exists():
            return {"success": False, "message": "Depixelization script not found"}

        # Build commands for all search images
        tasks = []
        
        for img_name in SEARCH_IMAGES:
            search_path = search_dir / img_name
            if not search_path.exists():
                continue
            
            output_path = OUTPUT_DIR / f"{unique_id}_{img_name.replace('.png', '')}.png"
            
            cmd = [
                "python3",
                str(depix_script),
                "-p", str(input_path),
                "-s", str(search_path),
                "-o", str(output_path),
            ]
            tasks.append((img_name, cmd, output_path))

        # Run all depixelization processes in parallel
        async def run_depixelize(img_name, cmd, output_path):
            try:
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=120)
                
                if process.returncode == 0 and output_path.exists():
                    return {
                        "success": True,
                        "search_image": img_name,
                        "output_url": f"/tools/depixelize/download/{output_path.name}",
                    }
                else:
                    error_msg = stderr.decode() if stderr else "Unknown error"
                    return {
                        "success": False,
                        "search_image": img_name,
                        "error": error_msg.strip(),
                    }
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                return {
                    "success": False,
                    "search_image": img_name,
                    "error": "Process timeout (120s)",
                }

        results = await asyncio.gather(*[run_depixelize(*task) for task in tasks])
        
        # Separate successful and failed results
        successful = [r for r in results if r["success"]]
        failed = [r for r in results if not r["success"]]
        
        return {
            "success": True,
            "message": f"Processed with {len(successful)}/{len(tasks)} search images",
            "results": successful,
            "failed_count": len(failed),
        }

    except HTTPException:
        raise
    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/download/{filename}")
async def download_result(filename: str):
    """Download depixelized result."""
    file_path = OUTPUT_DIR / filename
    if file_path.exists():
        return FileResponse(file_path, media_type="image/png", filename=filename)
    return {"error": "File not found"}
