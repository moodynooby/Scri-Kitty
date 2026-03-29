"""Scri-Kitty - Unified toolkit homepage."""

import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Scri-Kitty",
    page_icon="🐱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for green theme
st.markdown("""
<style>
    :root {
        --primary-color: #006A4E;
        --primary-hover: #00503a;
    }

    /* Primary button styling */
    .stButton > button {
        background-color: var(--primary-color);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: 500;
    }
    .stButton > button:hover {
        background-color: var(--primary-hover);
    }

    /* Card styling */
    .tool-card {
        background-color: #f8f9fa;
        border-radius: 1rem;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 2px solid #e9ecef;
        transition: all 0.3s ease;
    }
    .tool-card:hover {
        border-color: var(--primary-color);
        box-shadow: 0 4px 12px rgba(0, 106, 78, 0.15);
    }

    /* Metric card styling */
    [data-testid="stMetricValue"] {
        color: var(--primary-color);
    }

    /* Hide default Streamlit footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Tool definitions
TOOLS = [
    {
        "id": "doc-converter",
        "name": "Document Converter",
        "description": "Convert documents (PDF, Word, Excel, PowerPoint)",
        "icon": "📄",
        "page": "pages/1_📄_Document_Converter.py",
    },
    {
        "id": "depixelize",
        "name": "Depixelize",
        "description": "Recover text from pixelated images",
        "icon": "🖼️",
        "page": "pages/2_🖼️_Depixelize.py",
    },
    {
        "id": "noise-gen",
        "name": "Noise Generator",
        "description": "Generate newspaper grain/noise textures",
        "icon": "📰",
        "page": "pages/3_📰_Noise_Generator.py",
    },
        {
        "id": "csv-to-json",
        "name": "CSV to JSON",
        "description": "MERGE AND CONSOLIDATE CSV TO JSON",
        "icon": "📓",
        "page": "pages/4_📊_CSV_Merger.py",
    },

]

# Header
st.title("🐱 Scri-Kitty")
st.markdown("Your unified toolkit for everyday tasks")
st.divider()

# Tools grid
st.subheader("Available Tools")

cols = st.columns(3)

for idx, tool in enumerate(TOOLS):
    col = cols[idx % 3]
    with col:
        # Create clickable card using link_button
        st.markdown(f"""
        <div class="tool-card">
            <h2 style="margin: 0; font-size: 2.5rem;">{tool['icon']}</h2>
            <h3 style="margin: 0.5rem 0; color: var(--primary-color);">
                {tool['name']}
            </h3>
            <p style="color: #666; font-size: 0.9rem;">{tool['description']}</p>
        </div>
        """, unsafe_allow_html=True)

        # Navigation button
        if st.button(f"Open {tool['name']}", key=tool['id'], use_container_width=True):
            st.switch_page(tool['page'])

st.divider()

# Footer
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("**🐱 Scri-Kitty**")
with col2:
    st.markdown("Unified Toolkit v0.3.0")
with col3:
    st.markdown("Built with Streamlit")
