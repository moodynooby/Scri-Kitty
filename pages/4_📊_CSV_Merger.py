"""CSV Merger & JSON Converter."""

import tempfile
from pathlib import Path

import streamlit as st

from backend.csv_merger import process_csv_to_json

st.set_page_config(
    page_title="CSV Merger - Scri-Kitty",
    page_icon="📊",
    layout="wide",
)

st.title("📊 CSV Merger & JSON Converter")
st.markdown("Merge multiple CSV files and convert to JSON format")
st.divider()

st.subheader("📥 Upload CSV Files")
uploaded_files = st.file_uploader(
    "Upload CSV files to merge",
    type=["csv"],
    accept_multiple_files=True,
    help="Upload one or more CSV files",
)

if uploaded_files:
    st.success(f"✅ Uploaded {len(uploaded_files)} file(s)")
    with st.expander("📁 View uploaded files"):
        for f in uploaded_files:
            st.markdown(f"- `{f.name}` ({f.size / 1024:.1f} KB)")

st.divider()
st.subheader("⚙️ Output Settings")

col1, col2, col3 = st.columns(3)

with col1:
    version = st.text_input("Version", value="1.0.0")

with col2:
    semester_id = st.text_input("Semester ID", value="monsoon_2025")

with col3:
    semester_name = st.text_input("Semester Name", value="Monsoon Semester 2025")

output_filename = st.text_input("Output filename", value="courses.json")

st.divider()

if st.button(
    "🔄 Process & Convert",
    type="primary",
    use_container_width=True,
    disabled=not uploaded_files,
):
    if not uploaded_files:
        st.error("Please upload at least one CSV file")
    else:
        temp_paths = []
        temp_dir = Path(tempfile.gettempdir()) / "scri-kitty" / "csv-merge"
        temp_dir.mkdir(parents=True, exist_ok=True)

        for f in uploaded_files:
            temp_path = temp_dir / f.name
            temp_path.write_bytes(f.getvalue())
            temp_paths.append(str(temp_path))

        with st.status(
            f"Processing {len(temp_paths)} file(s)...", expanded=True
        ) as status:
            try:
                output_path = temp_dir / output_filename

                result = process_csv_to_json(
                    file_paths=temp_paths,
                    output_path=str(output_path),
                    version=version,
                    semester_id=semester_id,
                    semester_name=semester_name,
                )

                status.update(
                    label=f"✅ Processed {len(result['sections'])} sections",
                    state="complete",
                )

                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Total Sections", result["metadata"]["totalSections"])
                    st.metric("Total Courses", result["metadata"]["totalCourses"])
                with col_b:
                    st.metric("Min Credits", result["metadata"]["creditsRange"]["min"])
                    st.metric("Max Credits", result["metadata"]["creditsRange"]["max"])

                st.markdown(
                    f"**Subjects:** {', '.join(result['metadata']['subjects'])}"
                )

                st.divider()
                st.subheader("📋 Preview (First 3 Sections)")
                for section in result["sections"][:3]:
                    with st.expander(
                        f"Section {section['sectionNumber']} - {section['courseCode']}"
                    ):
                        st.json(section)

                st.divider()
                st.subheader("📥 Download")

                with open(output_path, "r") as f:
                    json_content = f.read()

                st.download_button(
                    label="📥 Download JSON",
                    data=json_content,
                    file_name=output_filename,
                    mime="application/json",
                    use_container_width=True,
                )

            except Exception as e:
                status.update(label=f"❌ Error: {str(e)}", state="error")
                st.error(f"Processing failed: {str(e)}")

st.divider()
with st.expander("ℹ️ About this tool"):
    st.markdown("""
**What this tool does:**
1. Merges multiple CSV files
2. Parses course schedules and extracts time slots
3. Converts to a structured JSON format

**Expected CSV format:**
- Course Code, Course Name, Credits, Faculty, Term, Schedule

**Output JSON schema:**
- Sections with course info, time slots, and metadata
""")
