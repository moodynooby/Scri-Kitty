import streamlit as st
import os
from pathlib import Path
from backend.csv_merger import process_csv_to_json
from datetime import datetime


st.title("CSV Merger & JSON Converter")

st.markdown("""
This module merges multiple course CSV files and converts them to JSON format.
The output follows the schema with sections, timeSlots, and metadata.
""")

source_option = st.radio("Select source", ["Upload files", "Use local files"])

uploaded_files = []
local_files = []

if source_option == "Upload files":
    st.subheader("Upload CSV Files")
    uploaded_files = st.file_uploader(
        "Upload CSV files to merge", type=["csv"], accept_multiple_files=True
    )
    if uploaded_files:
        st.write(f"Uploaded {len(uploaded_files)} files:")
        for f in uploaded_files:
            st.write(f"- {f.name}")
else:
    st.subheader("Select Local CSV Files")
    csv_dir = Path("/home/manas/Desktop/Scri-Kitty")
    csv_files = list(csv_dir.glob("*.csv"))
    if csv_files:
        selected_files = st.multiselect(
            "Select CSV files to merge",
            options=[f.name for f in csv_files],
            default=[f.name for f in csv_files],
        )
        local_files = [str(csv_dir / f) for f in selected_files]
    else:
        st.warning("No CSV files found in the project directory")

st.subheader("Output Settings")

col1, col2, col3 = st.columns(3)

with col1:
    version = st.text_input("Version", value="1.0.0")

with col2:
    semester_id = st.text_input("Semester ID", value="monsoon_2025")

with col3:
    semester_name = st.text_input("Semester Name", value="Monsoon Semester 2025")

output_filename = st.text_input("Output filename", value="courses.json")

if st.button("Process & Convert"):
    file_paths = []

    if source_option == "Upload files":
        if not uploaded_files:
            st.error("Please upload at least one CSV file")
            st.stop()
        temp_paths = []
        for f in uploaded_files:
            temp_path = f"/tmp/{f.name}"
            with open(temp_path, "wb") as fp:
                fp.write(f.getvalue())
            temp_paths.append(temp_path)
        file_paths = temp_paths
    else:
        if not local_files:
            st.error("Please select at least one CSV file")
            st.stop()
        file_paths = local_files

    with st.spinner("Processing CSV files..."):
        try:
            output_path = f"/tmp/{output_filename}"

            result = process_csv_to_json(
                file_paths=file_paths,
                output_path=output_path,
                version=version,
                semester_id=semester_id,
                semester_name=semester_name,
            )

            st.success(f"Successfully processed {len(result['sections'])} sections!")

            st.subheader("Metadata")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Sections", result["metadata"]["totalSections"])
                st.metric("Total Courses", result["metadata"]["totalCourses"])
            with col2:
                st.metric("Min Credits", result["metadata"]["creditsRange"]["min"])
                st.metric("Max Credits", result["metadata"]["creditsRange"]["max"])

            st.write("Subjects:", ", ".join(result["metadata"]["subjects"]))

            st.subheader("Preview (First 3 Sections)")
            preview_sections = result["sections"][:3]
            for section in preview_sections:
                st.json(section)

            with open(output_path, "r") as f:
                json_content = f.read()

            st.download_button(
                label="Download JSON",
                data=json_content,
                file_name=output_filename,
                mime="application/json",
            )

        except Exception as e:
            st.error(f"Error: {str(e)}")
