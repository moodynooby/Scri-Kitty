"""Universal Document Converter - Pure Python."""

import asyncio
import tempfile
from pathlib import Path

import streamlit as st

from backend.document_converter import (
    OUTPUT_FORMATS,
    DocumentConverter,
)
from backend.ocr_processor import OCRProcessor

st.set_page_config(
    page_title="Document Converter - Scri-Kitty",
    page_icon="📄",
    layout="wide",
)

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []
if "converted_files" not in st.session_state:
    st.session_state.converted_files = []
if "processor" not in st.session_state:
    temp_base = Path(tempfile.gettempdir()) / "scri-kitty"
    upload_dir = temp_base / "converter-uploads"
    output_dir = temp_base / "converter-outputs"
    st.session_state.processor = DocumentConverter(upload_dir, output_dir)
if "ocr_processor" not in st.session_state:
    st.session_state.ocr_processor = OCRProcessor()
if "scanned_info" not in st.session_state:
    st.session_state.scanned_info = {}

st.title("📄 Document Converter")
st.markdown("Convert documents to your preferred format")
st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Upload Files")
    uploaded_files = st.file_uploader(
        "Choose files",
        type=["docx", "pdf", "xlsx", "csv", "pptx"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded_files:
        for file in uploaded_files:
            if any(
                f["name"] == file.name and f["size"] == file.size
                for f in st.session_state.uploaded_files
            ):
                continue

            content = file.read()
            is_valid, error_msg = st.session_state.processor.validate_file(
                file.name, len(content)
            )

            if not is_valid:
                st.error(f"❌ {file.name}: {error_msg}")
                continue

            uploaded_file = st.session_state.processor.save_file(file.name, content)
            file_info = {
                "name": file.name,
                "size": len(content),
                "uploaded_file": uploaded_file,
            }

            if uploaded_file.ext == "pdf":
                is_scanned, word_count = st.session_state.ocr_processor.check_pdf_text(
                    uploaded_file.path
                )
                file_info["is_scanned"] = is_scanned
                file_info["word_count"] = word_count
                st.session_state.scanned_info[file.name] = {
                    "is_scanned": is_scanned,
                    "word_count": word_count,
                }
                if is_scanned:
                    st.warning(f"🔍 Scanned PDF detected: {file.name}")
                else:
                    st.success(f"✅ {file.name}")
            else:
                st.success(f"✅ {file.name}")

            st.session_state.uploaded_files.append(file_info)

with col2:
    st.subheader("2. Choose Format")
    output_format = st.selectbox(
        "Convert to",
        options=list(OUTPUT_FORMATS.keys()),
        format_func=lambda x: f"{OUTPUT_FORMATS[x]} (.{x})",
        label_visibility="collapsed",
    )

if st.session_state.uploaded_files:
    st.divider()
    st.subheader("3. Convert")

    with st.expander(f"📁 {len(st.session_state.uploaded_files)} file(s) selected"):
        for file_info in st.session_state.uploaded_files:
            col_a, col_b = st.columns([4, 1])
            with col_a:
                st.markdown(f"**{file_info['name']}**")
                st.caption(f"{file_info['size'] / 1024:.1f} KB")
            with col_b:
                if st.button("🗑️", key=f"del_{file_info['name']}"):
                    st.session_state.uploaded_files = [
                        f
                        for f in st.session_state.uploaded_files
                        if f["name"] != file_info["name"]
                    ]
                    if file_info["name"] in st.session_state.scanned_info:
                        del st.session_state.scanned_info[file_info["name"]]
                    st.rerun()

    has_errors = False
    for file_info in st.session_state.uploaded_files:
        ext = file_info["uploaded_file"].ext
        is_valid, msg = st.session_state.processor.validate_conversion(
            ext, output_format
        )
        if not is_valid:
            has_errors = True
            st.warning(f"⚠️ {file_info['name']}: {msg}")

    if st.button(
        "🔄 Convert",
        type="primary",
        use_container_width=True,
        disabled=not st.session_state.uploaded_files or has_errors,
    ):
        results = []
        with st.status("Converting files...", expanded=True) as status:
            for i, file_info in enumerate(st.session_state.uploaded_files):
                uploaded_file = file_info["uploaded_file"]
                st.markdown(f"Processing: {uploaded_file.name}")

                result = asyncio.run(
                    st.session_state.processor.convert(uploaded_file, output_format)
                )
                results.append((file_info["name"], result))

            success_count = sum(1 for _, r in results if r.success)
            failed_count = len(results) - success_count
            if success_count == len(results):
                status.update(
                    label=f"✅ {success_count} file(s) converted",
                    state="complete",
                )
            else:
                status.update(
                    label=f"⚠️ {success_count} succeeded, "
                    f"{failed_count} failed",
                    state="error",
                )

        for original_name, result in results:
            if result.success:
                st.success(f"✅ {original_name} → {result.output_name}")
            else:
                st.error(f"❌ {original_name}: {result.error}")

        st.session_state.converted_files = [
            (name, r) for name, r in results if r.success
        ]

    if st.session_state.converted_files:
        st.divider()
        st.subheader("📥 Download")

        if len(st.session_state.converted_files) > 1:
            output_files = [
                r.output_name for _, r in st.session_state.converted_files
            ]
            if st.session_state.processor.create_zip(output_files, "converted.zip"):
                zip_path = st.session_state.processor.output_dir / "converted.zip"
                with open(zip_path, "rb") as f:
                    st.download_button(
                        "📦 Download All (ZIP)",
                        data=f.read(),
                        file_name="converted.zip",
                        mime="application/zip",
                        use_container_width=True,
                    )

        for _, result in st.session_state.converted_files:
            output_path = st.session_state.processor.get_output_path(result.output_name)
            if output_path:
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**{result.output_name}**")
                with col2:
                    with open(output_path, "rb") as f:
                        st.download_button(
                            "📥",
                            data=f.read(),
                            file_name=result.output_name,
                            mime="application/octet-stream",
                            use_container_width=True,
                        )

if st.button("🆕 New Conversion"):
    st.session_state.uploaded_files = []
    st.session_state.converted_files = []
    st.session_state.scanned_info = {}
    st.rerun()
