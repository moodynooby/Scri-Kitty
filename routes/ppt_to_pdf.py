"""PPT to PDF converter routes."""

import os
import subprocess
import tempfile
import uuid
from pathlib import Path
from fastapi import APIRouter, Request, UploadFile, File
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Temporary storage for uploads
UPLOAD_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "ppt-uploads"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "scri-kitty" / "ppt-outputs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {'.ppt', '.pptx', '.doc', '.docx'}


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@router.get("/", response_class=HTMLResponse)
async def ppt_to_pdf_page(request: Request):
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
        safe_name = "".join(c if c.isalnum() or c in '._-' else '_' for c in file.filename)
        filename = f"{unique_id}_{safe_name}"

        filepath = UPLOAD_DIR / filename
        content = await file.read()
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
            # Run LibreOffice conversion
            result = subprocess.run(
                ['libreoffice', '--headless', '--norestore', '--convert-to', 'pdf',
                 '--outdir', str(OUTPUT_DIR), str(filepath)],
                capture_output=True,
                text=True,
                timeout=120,
            )

            if result.returncode == 0:
                # Get the base name without extension
                base_name = Path(filename).stem
                pdf_name = f"{base_name}.pdf"
                pdf_path = OUTPUT_DIR / pdf_name

                if pdf_path.exists():
                    results.append({
                        'name': original_name,
                        'pdf_name': pdf_name,
                        'success': True,
                    })
                else:
                    failed.append({
                        'name': original_name,
                        'error': result.stderr or 'PDF not created',
                    })
            else:
                failed.append({
                    'name': original_name,
                    'error': result.stderr or 'Conversion failed',
                })

        except subprocess.TimeoutExpired:
            failed.append({'name': original_name, 'error': 'Conversion timeout'})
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
