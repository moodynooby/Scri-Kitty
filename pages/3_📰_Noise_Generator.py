"""Noise Generator tool page."""

import tempfile
from pathlib import Path

import streamlit as st

from backend.noise_generator import NoiseGenerator

# Constants
MIN_DIMENSION = 10
MAX_DIMENSION = 2000
MIN_QUALITY = 1
MAX_QUALITY = 100

st.set_page_config(
    page_title="Noise Generator - Scri-Kitty",
    page_icon="📰",
    layout="wide",
)

if "generated_noise" not in st.session_state:
    st.session_state.generated_noise = None
if "generator" not in st.session_state:
    temp_base = Path(tempfile.gettempdir()) / "scri-kitty"
    output_dir = temp_base / "noise-outputs"
    st.session_state.generator = NoiseGenerator(output_dir)

st.title("📰 Noise Generator")
st.markdown("Generate newspaper grain/noise textures")
st.divider()

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("⚙️ Settings")

    width = st.slider("Width (pixels)", MIN_DIMENSION, MAX_DIMENSION, 150)
    height = st.slider("Height (pixels)", MIN_DIMENSION, MAX_DIMENSION, 150)
    quality = st.slider("Quality", MIN_QUALITY, MAX_QUALITY, 60)

    st.caption(f"Output: {width} × {height} px | Quality: {quality}%")

with col2:
    st.subheader("📋 Info")
    st.info("""
    **Use cases:**
    - Add realistic newspaper texture
    - Create vintage/retro effects
    - Generate placeholder textures
    - Simulate film grain
    """)

st.divider()

if st.button("🎲 Generate Noise Texture", type="primary", use_container_width=True):
    with st.status("Generating texture...") as status:
        result = st.session_state.generator.generate_noise_texture(
            width, height, quality
        )

        if result.success:
            st.session_state.generated_noise = result
            status.update(label=f"✅ Generated: {width}×{height}", state="complete")
            st.rerun()
        else:
            status.update(label=f"❌ Failed: {result.error}", state="error")
            st.error(result.error)

if st.session_state.generated_noise:
    st.divider()
    st.subheader("📤 Result")

    result = st.session_state.generated_noise
    noise_path = st.session_state.generator.get_texture_path(
        result.output_url.split("/")[-1]
    )

    if noise_path:
        col_preview, col_download = st.columns([2, 1])

        with col_preview:
            st.image(
                noise_path,
                caption=f"Noise texture ({width} × {height})",
                use_container_width=True,
            )

        with col_download:
            st.markdown("### Details")
            st.markdown(f"**Dimensions:** {width} × {height}")
            st.markdown(f"**Quality:** {quality}")
            st.markdown(f"**Size:** {result.size / 1024:.1f} KB")
            st.markdown("**Format:** WebP")

            with open(noise_path, "rb") as f:
                st.download_button(
                    label="📥 Download",
                    data=f.read(),
                    file_name=f"noise_{width}x{height}.webp",
                    mime="image/webp",
                    use_container_width=True,
                )

if st.button("🔄 Generate Another", use_container_width=True):
    st.session_state.generated_noise = None
    st.rerun()

st.divider()
st.info("""
**Tips:**
- Higher quality = larger file size
- Typical newspaper grain: 100-200px at 50-70% quality
- WebP provides good compression
""")
