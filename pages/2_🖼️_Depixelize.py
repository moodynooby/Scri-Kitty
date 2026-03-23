"""Depixelize tool page."""

import asyncio
import tempfile
from pathlib import Path

import streamlit as st

from backend.depixelize_processor import DepixelizeProcessor, MAX_FILE_SIZE, ALLOWED_EXTENSIONS

# Page configuration
st.set_page_config(
    page_title="Depixelize - Scri-Kitty",
    page_icon="🖼️",
    layout="wide",
)

# Initialize session state
if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None
if "processing_complete" not in st.session_state:
    st.session_state.processing_complete = False
if "results" not in st.session_state:
    st.session_state.results = []
if "processor" not in st.session_state:
    # Set up temp directories for this session
    temp_base = Path(tempfile.gettempdir()) / "scri-kitty"
    upload_dir = temp_base / "depixelize-uploads"
    output_dir = temp_base / "depixelize-outputs"
    base_dir = Path(__file__).parent.parent
    st.session_state.processor = DepixelizeProcessor(upload_dir, output_dir, base_dir)

# Header
st.title("🖼️ Depixelize")
st.markdown("Recover text from pixelated images")
st.divider()

# Back button
if st.button("← Back to Home", use_container_width=False):
    st.switch_page("app.py")

st.divider()

# File uploader
st.subheader("Upload Pixelated Image")
uploaded_file = st.file_uploader(
    "Upload a pixelated image",
    type=["png", "jpg", "jpeg", "webp"],
    help=f"Maximum file size: {MAX_FILE_SIZE // 1024 // 1024}MB",
)

if uploaded_file:
    # Check if it's a new upload
    if st.session_state.uploaded_image is None or st.session_state.uploaded_image["name"] != uploaded_file.name:
        content = uploaded_file.read()
        
        # Validate file
        is_valid, error_msg = st.session_state.processor.validate_file(uploaded_file.name, len(content))
        
        if not is_valid:
            st.error(f"❌ {error_msg}")
            st.session_state.uploaded_image = None
            st.session_state.processing_complete = False
            st.session_state.results = []
        else:
            # Save image
            image_path = asyncio.run(st.session_state.processor.save_image(uploaded_file.name, content))
            
            st.session_state.uploaded_image = {
                "name": uploaded_file.name,
                "size": len(content),
                "path": image_path,
            }
            st.session_state.processing_complete = False
            st.session_state.results = []
            
            st.success(f"✅ Uploaded: {uploaded_file.name}")
            st.image(content, caption="Uploaded image", use_container_width=True)

# Process button
if st.session_state.uploaded_image and not st.session_state.processing_complete:
    if st.button("🔍 Depixelize Image", type="primary", use_container_width=True):
        with st.spinner("Processing image with multiple search patterns..."):
            image_path = st.session_state.uploaded_image["path"]
            results = asyncio.run(st.session_state.processor.process_image(image_path))
            
            st.session_state.results = results
            st.session_state.processing_complete = True
            
            # Clean up upload
            st.session_state.processor.cleanup_upload(image_path)
            
            # Display results
            successful = [r for r in results if r.success]
            failed = [r for r in results if not r.success]
            
            if successful:
                st.success(f"✅ Processed successfully with {len(successful)} search pattern(s)")
            if failed:
                st.warning(f"⚠️ {len(failed)} search pattern(s) failed")

# Display results
if st.session_state.processing_complete and st.session_state.results:
    st.divider()
    st.subheader("Results")
    
    successful = [r for r in st.session_state.results if r.success]
    failed = [r for r in st.session_state.results if not r.success]
    
    if successful:
        st.markdown("### ✅ Successful Results")
        
        for idx, result in enumerate(successful):
            result_path = st.session_state.processor.get_result_path(result.output_url.split("/")[-1])
            
            if result_path:
                with open(result_path, "rb") as f:
                    cols = st.columns([2, 1])
                    
                    with cols[0]:
                        st.image(f.read(), caption=f"Result using: {result.search_image}", use_container_width=True)
                    
                    with cols[1]:
                        st.markdown(f"**Search Pattern:**")
                        st.caption(result.search_image.replace(".png", "").replace("_", " ").title())
                        f.seek(0)
                        st.download_button(
                            label="📥 Download",
                            data=f.read(),
                            file_name=f"depixelized_{idx+1}.png",
                            mime="image/png",
                            use_container_width=True,
                        )
                    st.divider()
    
    if failed:
        with st.expander(f"⚠️ View {len(failed)} failed attempts"):
            for result in failed:
                st.markdown(f"**{result.search_image}:** {result.error}")

# Info section
st.divider()
st.info("""
**How it works:**
The tool tries multiple search image patterns to find the best match for your pixelated text.
Different patterns work better for different fonts and pixelation styles.

**Tips:**
- Works best with pixelated text from screenshots
- Try different search patterns for best results
- Supports PNG, JPG, JPEG, and WebP formats
""")
