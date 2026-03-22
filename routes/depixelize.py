"""Depixelization tool routes."""

import os
import subprocess
import tempfile
import uuid
from pathlib import Path
from fastapi import APIRouter, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Temporary storage for uploads
UPLOAD_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "uploads"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "outputs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/", response_class=HTMLResponse)
async def depixelize_page(request: Request):
    """Render the depixelization tool page."""
    return templates.TemplateResponse(
        "tools/depixelize.html",
        {
            "request": request,
            "app_name": "Scri-Kitty",
            "page_title": "Depixelize",
        },
    )


@router.post("/api/process")
async def process_depixelize(
    image: UploadFile = File(...),
    search_image: str = Form(default="debruinseq_notepad_Windows10_closeAndSpaced.png"),
):
    """Process an image for depixelization."""
    try:
        # Save uploaded image
        unique_id = str(uuid.uuid4())[:8]
        input_path = UPLOAD_DIR / f"{unique_id}_{image.filename}"
        output_path = OUTPUT_DIR / f"{unique_id}_output.png"

        content = await image.read()
        input_path.write_bytes(content)

        # Find search image path (in services directory)
        search_path = Path("services") / "Depixelization_poc" / "images" / "searchimages" / search_image
        if not search_path.exists():
            # Try alternate path
            search_path = Path(__file__).parent.parent / "services" / "Depixelization_poc" / "images" / "searchimages" / search_image

        # Run depixelization
        depix_script = Path("services") / "Depixelization_poc" / "depix.py"
        if not depix_script.exists():
            depix_script = Path(__file__).parent.parent / "services" / "Depixelization_poc" / "depix.py"

        cmd = [
            "python3",
            str(depix_script),
            "-p", str(input_path),
            "-s", str(search_path),
            "-o", str(output_path),
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode == 0 and output_path.exists():
            return {
                "success": True,
                "message": "Depixelization completed",
                "output_url": f"/tools/depixelize/download/{output_path.name}",
            }
        else:
            return {
                "success": False,
                "message": f"Depixelization failed: {result.stderr or 'Unknown error'}",
            }

    except subprocess.TimeoutExpired:
        return {"success": False, "message": "Process timeout"}
    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/download/{filename}")
async def download_result(filename: str):
    """Download depixelized result."""
    file_path = OUTPUT_DIR / filename
    if file_path.exists():
        return FileResponse(file_path, media_type="image/png", filename=filename)
    return {"error": "File not found"}
