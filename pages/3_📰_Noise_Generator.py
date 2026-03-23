"""Noise Generator tool page."""

from pathlib import Path
import tempfile

import streamlit as st

from backend.noise_generator import NoiseGenerator, MIN_DIMENSION, MAX_DIMENSION, MIN_QUALITY, MAX_QUALITY

# Page configuration
st.set_page_config(
    page_title="Noise Generator - Scri-Kitty",
    page_icon="📰",
    layout="wide",
)

# Initialize session state
if "generated_noise" not in st.session_state:
    st.session_state.generated_noise = None
if "generator" not in st.session_state:
    # Set up output directory for this session
    temp_base = Path(tempfile.gettempdir()) / "scri-kitty"
    output_dir = temp_base / "noise-outputs"
    st.session_state.generator = NoiseGenerator(output_dir)

# Header
st.title("📰 Noise Generator")
st.markdown("Generate newspaper grain/noise textures")
st.divider()

# Back button
if st.button("← Back to Home", use_container_width=False):
    st.switch_page("app.py")

st.divider()

# Parameters
st.subheader("Generation Settings")

col1, col2, col3 = st.columns(3)

with col1:
    width = st.slider(
        "Width (pixels)",
        min_value=MIN_DIMENSION,
        max_value=MAX_DIMENSION,
        value=150,
        help="Horizontal dimension of the noise texture",
    )

with col2:
    height = st.slider(
        "Height (pixels)",
        min_value=MIN_DIMENSION,
        max_value=MAX_DIMENSION,
        value=150,
        help="Vertical dimension of the noise texture",
    )

with col3:
    quality = st.slider(
        "Quality",
        min_value=MIN_QUALITY,
        max_value=MAX_QUALITY,
        value=60,
        help="WebP compression quality (1-100)",
    )

# Display current settings
st.caption(f"Output size: {width} × {height} pixels | Quality: {quality}%")

# Generate button
if st.button("🎲 Generate Noise Texture", type="primary", use_container_width=True):
    with st.spinner("Generating noise texture..."):
        result = st.session_state.generator.generate_noise_texture(width, height, quality)
        
        if result.success:
            st.session_state.generated_noise = result
            st.success(f"✅ Noise texture generated ({result.size / 1024:.1f} KB)")
        else:
            st.error(f"❌ Generation failed: {result.error}")

# Display result
if st.session_state.generated_noise:
    st.divider()
    st.subheader("Generated Texture")
    
    result = st.session_state.generated_noise
    noise_path = st.session_state.generator.get_texture_path(result.output_url.split("/")[-1])
    
    if noise_path:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.image(noise_path, caption=f"Noise texture ({width} × {height})", use_container_width=True)
        
        with col2:
            st.markdown("### Details")
            st.markdown(f"- **Dimensions:** {width} × {height}")
            st.markdown(f"- **Quality:** {quality}")
            st.markdown(f"- **Size:** {result.size / 1024:.1f} KB")
            st.markdown(f"- **Format:** WebP")
            
            with open(noise_path, "rb") as f:
                st.download_button(
                    label="📥 Download",
                    data=f.read(),
                    file_name=f"noise_{width}x{height}.webp",
                    mime="image/webp",
                    use_container_width=True,
                )

# Info section
st.divider()
st.info("""
**Use cases:**
- Add realistic newspaper texture to designs
- Create vintage/retro effects
- Generate placeholder textures for testing
- Simulate film grain in photos

**Tips:**
- Higher quality = larger file size
- Typical newspaper grain: 100-200 pixels at 50-70% quality
- WebP format provides good compression with minimal quality loss
""")
