"""PPT to PDF converter routes."""

import asyncio
import os
import tempfile
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates

from dependencies import get_templates_dep

router = APIRouter()


# Temporary storage for uploads
UPLOAD_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "ppt-uploads"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "ppt-outputs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {'ppt', 'pptx', 'doc', 'docx'}
MAX_FILE_SIZE = 500 * 1024 * 1024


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
async def ppt_to_pdf_page(
    request: Request,
    templates: Jinja2Templates = Depends(get_templates_dep),
):
    """Render the PPT to PDF converter page."""
    return templates.TemplateResponse(
        "tools/ppt_to_pdf.html",
        {
            "request": request,
            "app_name": "Scri-Kitty",
            "page_title": "PPT to PDF",
        },
    )


@router.post("/api/upload")
async def upload_files(files: list[UploadFile] = File(...)):
    """Handle multiple file uploads."""
    uploaded = []
    errors = []

    for file in files:
        if not file.filename:
            errors.append({'error': 'Empty filename'})
            continue

        if not allowed_file(file.filename):
            errors.append({
                'filename': file.filename,
                'error': f'Invalid file type. Use: {", ".join(ALLOWED_EXTENSIONS)}'
            })
            continue

        # Add unique ID to avoid conflicts
        unique_id = str(uuid.uuid4())[:8]
        safe_name = safe_filename(file.filename)
        filename = f"{unique_id}_{safe_name}"

        filepath = UPLOAD_DIR / filename
        content = await file.read()
        
        # Check file size
        if len(content) > MAX_FILE_SIZE:
            errors.append({
                'filename': file.filename,
                'error': f'File too large. Maximum size: {MAX_FILE_SIZE // 1024 // 1024}MB'
            })
            continue
        
        filepath.write_bytes(content)

        uploaded.append({
            'id': unique_id,
            'name': file.filename,
            'filename': filename,
            'size': len(content),
        })

    return {'uploaded': uploaded, 'errors': errors}


@router.post("/api/convert")
async def convert_files(data: dict):
    """Convert uploaded files to PDF."""
    files = data.get('files', [])

    if not files:
        return {'error': 'No files selected'}

    results = []
    failed = []

    for file_info in files:
        filename = file_info.get('filename')
        original_name = file_info.get('name')

        if not filename:
            failed.append({'name': original_name, 'error': 'Invalid file info'})
            continue

        filepath = UPLOAD_DIR / filename

        if not filepath.exists():
            failed.append({'name': original_name, 'error': 'File not found'})
            continue

        try:
            # Get the base name without extension
            base_name = Path(filename).stem
            pdf_name = f"{base_name}.pdf"
            pdf_path = OUTPUT_DIR / pdf_name

            # Run LibreOffice conversion using async subprocess
            cmd = [
                'libreoffice',
                '--headless',
                '--norestore',
                '--convert-to', 'pdf',
                '--outdir', str(OUTPUT_DIR),
                str(filepath)
            ]

            try:
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=120)
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                failed.append({'name': original_name, 'error': 'Conversion timeout (120s)'})
                # Clean up uploaded file
                try:
                    filepath.unlink()
                except:
                    pass
                continue

            if process.returncode == 0 and pdf_path.exists():
                results.append({
                    'name': original_name,
                    'pdf_name': pdf_name,
                    'success': True,
                })
            else:
                error_msg = stderr.decode() if stderr else 'Conversion failed'
                failed.append({
                    'name': original_name,
                    'error': error_msg,
                })

        except Exception as e:
            failed.append({'name': original_name, 'error': str(e)})

        finally:
            # Clean up uploaded file
            try:
                filepath.unlink()
            except:
                pass

    return {'converted': results, 'failed': failed}


@router.get("/api/files")
async def get_files():
    """Get list of converted PDF files."""
    files = []
    try:
        for filepath in OUTPUT_DIR.glob("*.pdf"):
            stat = filepath.stat()
            files.append({
                'name': filepath.name,
                'size': stat.st_size,
                'modified': stat.st_mtime,
            })
    except Exception:
        pass

    return {'files': files}


@router.get("/download/{filename}")
async def download_file(filename: str):
    """Download converted PDF."""
    filepath = OUTPUT_DIR / filename

    if not filepath.exists():
        return {'error': 'File not found'}

    return FileResponse(filepath, media_type="application/pdf", filename=filename)
