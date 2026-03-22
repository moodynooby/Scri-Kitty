# Scri-Kitty

A unified FastAPI-based homepage for managing multiple tools and scripts, featuring a modern Material Design 3 (M3) interface with a custom green theme.

## Features

- 🎨 **Material Design 3 UI** - Modern, responsive interface with custom green theme (#006A4E)
- 🔧 **Extensible Architecture** - Easy to add new tools as modular routes
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🌙 **Dark Mode Support** - Automatic theme switching based on system preference
- 📚 **Auto API Documentation** - Interactive Swagger UI at `/docs`

## Available Tools

| Tool | Description | Route |
|------|-------------|-------|
| 📄 PPT to PDF | Convert PowerPoint and Word files to PDF | `/tools/ppt-to-pdf` |
| 🖼️ Depixelize | Recover text from pixelated images | `/tools/depixelize` |
| 📰 Noise Generator | Generate newspaper grain/noise textures | `/tools/noise-gen` |

## Project Structure

```
Scri-Kitty/
├── main.py                      # FastAPI application entry point
├── config.py                    # Tool registry and configuration
├── routes/
│   ├── home.py                  # Homepage dashboard
│   ├── ppt_to_pdf.py            # PPT to PDF converter routes
│   ├── depixelize.py            # Depixelization tool routes
│   └── noise_gen.py             # Noise generator routes
├── services/
│   ├── Depixelization_poc/      # Depixelization scripts
│   ├── newspaper_noise/         # Noise generation scripts
│   └── ppt-to-pdf/              # PPT conversion scripts
├── static/
│   ├── css/
│   │   ├── m3-tokens.css        # M3 design tokens (colors, typography)
│   │   ├── components.css       # M3 component styles
│   │   └── main.css             # Layout and utility styles
│   └── js/
│       └── main.js              # Component interactions
├── templates/
│   ├── base.html                # Base layout with app bar and nav drawer
│   ├── home.html                # Dashboard homepage
│   └── tools/
│       ├── ppt_to_pdf.html
│       ├── depixelize.html
│       └── noise_gen.html
├── pyproject.toml
├── start.sh
└── README.md
```

## Prerequisites

- Python 3.12+
- uv (Python package manager)
- LibreOffice (for PPT to PDF conversion)

### Installing LibreOffice

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install libreoffice
```

**macOS:**
```bash
brew install libreoffice
```

**Windows:**
Download from [LibreOffice Official Site](https://www.libreoffice.org/download/)

## Installation

1. Navigate to the Scri-Kitty directory:
```bash
cd Scri-Kitty
```

2. Install dependencies using uv:
```bash
uv sync
```

## Running the Application

### Using the start script (recommended)

```bash
./start.sh
```

### Manual start

```bash
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Accessing the Application

Once running, open your browser and navigate to:

- **Homepage**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc

## Adding a New Tool

1. **Create the service** (if needed) in `services/`:
```python
# services/my_tool/processor.py
def process_data(input_data: str) -> dict:
    return {"result": "processed"}
```

2. **Create the routes** in `routes/`:
```python
# routes/my_tool.py
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def my_tool_page(request: Request):
    return templates.TemplateResponse("tools/my_tool.html", {"request": request})

@router.post("/api/process")
async def process_api(data: dict):
    # Your processing logic
    return {"success": True}
```

3. **Create the template** in `templates/tools/`:
```html
{% extends "base.html" %}
{% block content %}
<div class="tool-page">
  <h1>My Tool</h1>
  <!-- Your tool UI -->
</div>
{% endblock %}
```

4. **Register the tool** in `config.py`:
```python
ToolConfig(
    id="my-tool",
    name="My Tool",
    description="Description of my tool",
    icon="🔧",
    route="/tools/my-tool",
    external=False,
    enabled=True,
)
```

5. **Include the router** in `main.py`:
```python
from routes import my_tool
app.include_router(my_tool.router, prefix="/tools/my-tool", tags=["my-tool"])
```

## Configuration

Edit `config.py` to customize:

- `app_name`: Application name displayed in the UI
- `host`: Server host (default: 0.0.0.0)
- `port`: Server port (default: 8000)
- `tools`: List of available tools

## API Endpoints

### PPT to PDF

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tools/ppt-to-pdf/api/upload` | Upload files |
| POST | `/tools/ppt-to-pdf/api/convert` | Convert files to PDF |
| GET | `/tools/ppt-to-pdf/api/files` | List converted files |
| GET | `/tools/ppt-to-pdf/download/<filename>` | Download PDF |

### Depixelize

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tools/depixelize/api/process` | Process pixelated image |
| GET | `/tools/depixelize/download/<filename>` | Download result |

### Noise Generator

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tools/noise-gen/api/generate` | Generate noise texture |
| GET | `/tools/noise-gen/download/<filename>` | Download texture |

## Theming

The application uses Material Design 3 with a custom green theme. To customize colors, edit `static/css/m3-tokens.css`:

```css
:root {
  --md-sys-color-primary: #006A4E;  /* Change this */
  --md-sys-color-on-primary: #FFFFFF;
  /* ... other tokens */
}
```

## Troubleshooting

### LibreOffice not found (PPT to PDF)
Ensure LibreOffice is installed and in PATH:
```bash
libreoffice --version
```

### Import errors
Make sure all dependencies are installed:
```bash
uv sync
```

### Port already in use
Change the port in `config.py` or stop the process using port 8000.

## License

See LICENSE file for details.

## Contributing

1. Create a new branch for your feature
2. Make your changes
3. Test thoroughly
4. Submit a pull request
