# Scri-Kitty

A unified toolkit for everyday tasks, featuring a clean Streamlit interface with a custom green theme.

## Features

- 🎨 **Clean UI** - Modern, responsive interface with custom green theme (#006A4E)
- 🔧 **Extensible Architecture** - Easy to add new tools as modular pages
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🧹 **Auto Cleanup** - Temporary files automatically cleaned up after 1 hour
WEBSITE - ![ST CLOUD](image.png)
## Available Tools

| Tool | Description | Icon |
|------|-------------|------|
| 📄 Document Converter | Convert between all document formats (PDF, Word, Excel, PowerPoint, etc.) | `pages/1_📄_Document_Converter.py` |
| 🖼️ Depixelize | Recover text from pixelated images | `pages/2_🖼️_Depixelize.py` |
| 📰 Noise Generator | Generate newspaper grain/noise textures | `pages/3_📰_Noise_Generator.py` |
| 📊 CSV Merger | Merge and consolidate CSV files to JSON | `pages/4_📊_CSV_Merger.py` |

## Project Structure

```
Scri-Kitty/
├── app.py                          # Streamlit main dashboard
├── pages/                          # Tool pages (Streamlit multipage)
│   ├── 1_📄_PPT_to_PDF.py
│   ├── 2_🖼️_Depixelize.py
│   └── 3_📰_Noise_Generator.py
├── backend/                        # Backend service layer
│   ├── ppt_processor.py
│   ├── depixelize_processor.py
│   ├── noise_generator.py
│   └── file_manager.py
├── services/                       # External service scripts (e.g., depix.py)
├── .streamlit/
│   └── config.toml                 # Streamlit configuration
├── config.py                       # Shared configuration
├── utils.py                        # Shared utilities
├── pyproject.toml
└── README.md
```

## Prerequisites

- Python 3.12+
- uv (Python package manager)
- LibreOffice (for document conversion)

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

```bash
uv run streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Adding a New Tool

1. **Create the backend service** in `backend/`:
```python
# backend/my_tool.py
from pathlib import Path
from dataclasses import dataclass

@dataclass
class MyResult:
    success: bool
    output: str

class MyToolProcessor:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def process(self, input_data: str) -> MyResult:
        # Your processing logic
        return MyResult(success=True, output="processed")
```

2. **Create the page** in `pages/`:
```python
# pages/4_🔧_My_Tool.py
import streamlit as st
from backend.my_tool import MyToolProcessor

st.set_page_config(page_title="My Tool", page_icon="🔧")
st.title("🔧 My Tool")

# Initialize processor
if "processor" not in st.session_state:
    st.session_state.processor = MyToolProcessor(Path("/tmp/my-tool"))

# Your UI here
if st.button("Process"):
    result = st.session_state.processor.process("input")
    if result.success:
        st.success("Done!")
```

3. **Update the main dashboard** in `app.py`:
```python
TOOLS = [
    # ... existing tools ...
    {
        "id": "my-tool",
        "name": "My Tool",
        "description": "Description of my tool",
        "icon": "🔧",
        "page": "pages/4_🔧_My_Tool.py",
    },
]
```

4. **Add dependencies** to `pyproject.toml` if needed:
```toml
dependencies = [
    "streamlit",
    "pillow",
    "numpy",
    "my-new-dependency",  # Add here
]
```

## Configuration

Edit `.streamlit/config.toml` to customize:

- `primaryColor`: Theme color (default: #006A4E green)
- `port`: Server port (default: 8501)
- Other Streamlit settings

## How It Works

### Architecture

```
┌─────────────────────────────────────────┐
│           Streamlit Frontend            │
│  (app.py + pages/*.py)                  │
├─────────────────────────────────────────┤
│         Backend Service Layer           │
│  (backend/*.py - pure Python logic)     │
├─────────────────────────────────────────┤
│         External Dependencies           │
│  (LibreOffice, depix.py, etc.)          │
└─────────────────────────────────────────┘
```

### Session Management

- Each user session gets isolated temp directories
- Files are stored in system temp folder under `scri-kitty/`
- Automatic cleanup after 1 hour (configurable)

### File Flow

1. **Upload** → Session temp directory
2. **Process** → Backend service processes file
3. **Output** → Results stored in output directory
4. **Download** → User downloads result
5. **Cleanup** → Auto-deleted after TTL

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
Change the port in `.streamlit/config.toml`:
```toml
[server]
port = 8502
```

