"""PPT to PDF Converter tool page."""

import asyncio
import tempfile
from pathlib import Path

import streamlit as st

from backend.ppt_processor import PPTProcessor, UploadedFile, MAX_FILE_SIZE, ALLOWED_EXTENSIONS

# Page configuration
st.set_page_config(
    page_title="PPT to PDF - Scri-Kitty",
    page_icon="📄",
    layout="wide",
)

# Initialize session state
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []
if "converted_files" not in st.session_state:
    st.session_state.converted_files = []
if "processor" not in st.session_state:
    # Set up temp directories for this session
    temp_base = Path(tempfile.gettempdir()) / "scri-kitty"
    upload_dir = temp_base / "ppt-uploads"
    output_dir = temp_base / "ppt-outputs"
    st.session_state.processor = PPTProcessor(upload_dir, output_dir)

# Header
st.title("📄 PPT to PDF Converter")
st.markdown("Convert PowerPoint and Word files to PDF format")
st.divider()

# Back button
if st.button("← Back to Home", use_container_width=False):
    st.switch_page("app.py")

st.divider()

# File uploader
st.subheader("Upload Files")
uploaded_files = st.file_uploader(
    "Upload PowerPoint or Word files",
    type=["ppt", "pptx", "doc", "docx"],
    accept_multiple_files=True,
    help=f"Maximum file size: {MAX_FILE_SIZE // 1024 // 1024}MB",
)

if uploaded_files:
    # Process new uploads
    for file in uploaded_files:
        # Check if already uploaded
        if any(f["name"] == file.name and f["size"] == file.size for f in st.session_state.uploaded_files):
            continue

        content = file.read()
        
        # Validate file
        is_valid, error_msg = st.session_state.processor.validate_file(file.name, len(content))
        
        if not is_valid:
            st.error(f"❌ {file.name}: {error_msg}")
            continue

        # Save file
        uploaded_file = asyncio.run(st.session_state.processor.save_file(file.name, content))
        
        st.session_state.uploaded_files.append({
            "name": file.name,
            "size": len(content),
            "uploaded_file": uploaded_file,
        })
        
        st.success(f"✅ Uploaded: {file.name}")

# Display uploaded files
if st.session_state.uploaded_files:
    st.subheader("Uploaded Files")
    
    for file_info in st.session_state.uploaded_files:
        cols = st.columns([3, 1, 1])
        with cols[0]:
            st.markdown(f"**{file_info['name']}**")
            st.caption(f"{file_info['size'] / 1024:.1f} KB")
    
    # Convert button
    if st.button("🔄 Convert to PDF", type="primary", use_container_width=True):
        with st.spinner("Converting files to PDF..."):
            results = []
            
            for file_info in st.session_state.uploaded_files:
                uploaded_file = file_info["uploaded_file"]
                result = asyncio.run(st.session_state.processor.convert_to_pdf(uploaded_file))
                results.append(result)
                
                if result.success:
                    st.success(f"✅ {result.name} → {result.pdf_name}")
                else:
                    st.error(f"❌ {result.name}: {result.error}")
            
            # Store successful conversions
            st.session_state.converted_files = [r for r in results if r.success]
            
            # Clear uploaded files after conversion
            st.session_state.uploaded_files = []

# Display converted files for download
if st.session_state.converted_files:
    st.divider()
    st.subheader("Converted PDF Files")
    
    for result in st.session_state.converted_files:
        pdf_path = st.session_state.processor.get_pdf_path(result.pdf_name)
        
        if pdf_path:
            cols = st.columns([3, 1])
            with cols[0]:
                st.markdown(f"**{result.name}**")
                st.caption(f"→ {result.pdf_name}")
            
            with cols[1]:
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="📥 Download",
                        data=f.read(),
                        file_name=result.pdf_name,
                        mime="application/pdf",
                        use_container_width=True,
                    )

# Info section
st.divider()
st.info("""
**Supported formats:**
- PowerPoint: .ppt, .pptx
- Word: .doc, .docx

**Note:** LibreOffice is required for conversion. Files are automatically cleaned up after 1 hour.
""")
