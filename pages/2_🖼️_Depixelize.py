"""Depixelize tool - Recover text from pixelated images using depix."""

import asyncio
import tempfile
from pathlib import Path

import streamlit as st

from backend.depixelize_processor import DepixelizeProcessor

MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

st.set_page_config(
    page_title="Depixelize - Scri-Kitty",
    page_icon="🖼️",
    layout="wide",
)

if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None
if "results" not in st.session_state:
    st.session_state.results = []
if "processing" not in st.session_state:
    st.session_state.processing = False
if "processor" not in st.session_state:
    temp_base = Path(tempfile.gettempdir()) / "scri-kitty"
    upload_dir = temp_base / "depixelize-uploads"
    output_dir = temp_base / "depixelize-outputs"
    st.session_state.processor = DepixelizeProcessor(upload_dir, output_dir)


def validate_file(filename: str, content_size: int) -> tuple[bool, str | None]:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
    if content_size > MAX_FILE_SIZE:
        return False, f"File too large. Max: {MAX_FILE_SIZE // 1024 // 1024}MB"
    return True, None


def safe_filename(filename: str) -> str:
    import re

    filename = re.sub(r"[^\w\s.-]", "", filename)
    return filename.replace(" ", "_")


st.title("🖼️ Depixelize")
st.markdown("Recover text from pixelated images")
st.divider()

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("📥 Upload Image")

    uploaded_file = st.file_uploader(
        "Upload a pixelated image",
        type=list(ALLOWED_EXTENSIONS),
        help=f"Max size: {MAX_FILE_SIZE // 1024 // 1024}MB",
    )

    if uploaded_file:
        if (
            st.session_state.uploaded_image is None
            or st.session_state.uploaded_image["name"] != uploaded_file.name
        ):
            content = uploaded_file.read()
            is_valid, error_msg = validate_file(uploaded_file.name, len(content))

            if not is_valid:
                st.error(f"❌ {error_msg}")
                st.session_state.uploaded_image = None
            else:
                temp_base = Path(tempfile.gettempdir()) / "scri-kitty"
                upload_dir = temp_base / "depixelize-uploads"
                upload_dir.mkdir(parents=True, exist_ok=True)

                unique_id = Path(uploaded_file.name).stem[:8]
                safe_name = safe_filename(uploaded_file.name)
                stored_filename = f"{unique_id}_{safe_name}"
                image_path = upload_dir / stored_filename
                image_path.write_bytes(content)

                st.session_state.uploaded_image = {
                    "name": uploaded_file.name,
                    "size": len(content),
                    "path": image_path,
                    "content": content,
                }
                st.session_state.results = []
                st.rerun()

    if st.session_state.uploaded_image:
        st.success(f"✅ Uploaded: {st.session_state.uploaded_image['name']}")
        st.image(
            st.session_state.uploaded_image["content"],
            caption="Uploaded image",
            use_container_width=True,
        )

with col2:
    st.subheader("⚙️ Settings")
    st.info("""
    **How Depixelize works:**

    1. Takes a pixelated image as input
    2. Analyzes color patterns in the image
    3. Matches patterns to reconstruct text

    **Tips for best results:**
    - Works best on monospaced fonts
    - Ensure consistent pixelation
    - Clear, high-contrast images work best
    """)

st.divider()

if st.session_state.uploaded_image and not st.session_state.results:
    if st.button("🔍 Depixelize Image", type="primary", use_container_width=True):
        st.session_state.processing = True

        with st.status("Processing image...", expanded=True) as status:
            results = asyncio.run(
                st.session_state.processor.process_image(
                    st.session_state.uploaded_image["path"]
                )
            )

            st.session_state.results = [
                ("Result", r.output_path, r.error) for r in results
            ]
            st.session_state.processing = False

            success_count = sum(1 for _, path, _ in st.session_state.results if path)
            if success_count > 0:
                status.update(
                    label=f"✅ Completed: {success_count} result(s)", state="complete"
                )
            else:
                status.update(label="❌ Processing failed", state="error")

if st.session_state.results:
    st.divider()
    st.subheader("📤 Results")

    for idx, (label, result_path, error) in enumerate(st.session_state.results):
        if result_path:
            with open(result_path, "rb") as f:
                col_a, col_b = st.columns([2, 1])
                with col_a:
                    st.image(
                        f.read(),
                        caption=f"Depixelized: {label}",
                        use_container_width=True,
                    )
                with col_b:
                    st.markdown("**Download**")
                    f.seek(0)
                    st.download_button(
                        label="📥 Download",
                        data=f.read(),
                        file_name=f"depixelized_{idx + 1}.png",
                        mime="image/png",
                        use_container_width=True,
                    )
        else:
            st.error(f"❌ {error}")

if st.button("🆕 Upload New Image", use_container_width=True):
    st.session_state.uploaded_image = None
    st.session_state.results = []
    st.rerun()

st.divider()
st.info("""
**Note:** Depixelize works best on screenshots with monospaced fonts.
It may not work well on images with variable font sizes or complex layouts.
""")
