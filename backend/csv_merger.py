import csv
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional


def merge_csv_files(file_paths: List[str]) -> List[Dict[str, str]]:
    all_rows = []
    seen_ids = set()

    for file_path in file_paths:
        with open(file_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                course_id = row.get("Course ID", "").strip('"')
                if course_id and course_id not in seen_ids:
                    seen_ids.add(course_id)
                    all_rows.append(row)

    return all_rows


def parse_single_section(section_data: str) -> Optional[Dict[str, Any]]:
    day_pattern = r"\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b"
    time_pattern = r"\[?(\d{2}:\d{2})\s+to\s+(\d{2}:\d{2})\]?"
    section_match = re.search(r"Section\s+(\d+|[A-Z]+)", section_data)

    section_num = section_match.group(1) if section_match else "001"
    if len(section_num) == 1:
        section_num = f"00{section_num}"

    days = re.findall(day_pattern, section_data)
    times = re.findall(time_pattern, section_data)

    if not days or not times:
        return None

    start_time = times[0][0]
    end_time = times[0][1]

    day_map = {
        "Mon": "M",
        "Tue": "T",
        "Wed": "W",
        "Thu": "Th",
        "Fri": "F",
        "Sat": "Sa",
        "Sun": "Su",
    }

    time_slots = [
        {"day": day_map.get(day, day), "startTime": start_time, "endTime": end_time}
        for day in days
    ]

    return {"sectionNumber": section_num, "timeSlots": time_slots}


def parse_schedule(schedule_str: str) -> List[Dict[str, Any]]:
    sections = []
    if not schedule_str:
        return sections

    schedule_str = schedule_str.strip()

    section_pattern = r"(Section\s+\d+[A-Z]*(?:\s+\[.*?\])?.*?)(?=(?:Section\s+\d+|$))"
    matches = re.findall(section_pattern, schedule_str, re.DOTALL)

    for match in matches:
        section_data = parse_single_section(match)
        if section_data:
            sections.append(section_data)

    return sections


def parse_course_code(course_code_raw: str) -> Dict[str, str]:
    if not course_code_raw:
        return {"code": "", "subject": ""}

    code_match = re.match(r"^([A-Z]+)\d+", course_code_raw)
    subject = code_match.group(1) if code_match else ""

    code_clean = re.sub(r"\[.*?\]", "", course_code_raw).strip()

    return {"code": code_clean, "subject": subject}


def parse_faculty(faculty_str: str) -> str:
    if not faculty_str:
        return ""

    pattern = r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)"
    names = re.findall(pattern, faculty_str)

    if not names:
        return faculty_str.strip()

    unique_names = []
    seen = set()
    for name in names:
        if name not in seen:
            seen.add(name)
            unique_names.append(name)

    return ", ".join(unique_names[:3]) + ("..." if len(unique_names) > 3 else "")


def convert_to_json(
    csv_data: List[Dict[str, str]],
    version: str = "1.0.0",
    semester_id: str = "monsoon_2025",
    semester_name: str = "Monsoon Semester 2025",
) -> Dict[str, Any]:
    sections = []
    subjects = set()

    for row in csv_data:
        course_code_raw = row.get("Course Code", "").strip('"')
        course_name = row.get("Course Name", "").strip('"')
        credits_str = row.get("Credits", "").strip('"')
        faculty = row.get("Faculty", "").strip('"')
        term = row.get("Term", "").strip('"')
        schedule_str = row.get("Schedule", "").strip('"')

        parsed = parse_course_code(course_code_raw)
        course_code = parsed["code"]
        subject = parsed["subject"]

        try:
            credits = float(credits_str) if credits_str else 0
        except ValueError:
            credits = 0

        instructor = parse_faculty(faculty)
        parsed_sections = parse_schedule(schedule_str)

        term_lower = term.lower().replace(" ", "_") if term else "unknown"

        if subject:
            subjects.add(subject)

        if not parsed_sections:
            section = {
                "id": f"{course_code}-001-{term_lower}",
                "courseCode": course_code,
                "courseName": course_name,
                "sectionNumber": "001",
                "instructor": instructor,
                "credits": credits,
                "subject": subject,
                "capacity": 0,
                "enrolled": 0,
                "timeSlots": [],
            }
            sections.append(section)
        else:
            for i, parsed_sec in enumerate(parsed_sections):
                section = {
                    "id": f"{course_code}-{parsed_sec['sectionNumber']}-{term_lower}",
                    "courseCode": course_code,
                    "courseName": course_name,
                    "sectionNumber": parsed_sec["sectionNumber"],
                    "instructor": instructor,
                    "credits": credits,
                    "subject": subject,
                    "capacity": 0,
                    "enrolled": 0,
                    "timeSlots": parsed_sec["timeSlots"],
                }
                sections.append(section)

    credits_values = [s["credits"] for s in sections if s["credits"] > 0]

    result = {
        "version": version,
        "semesterId": semester_id,
        "semesterName": semester_name,
        "exportedAt": datetime.utcnow().isoformat() + "Z",
        "sections": sections,
        "metadata": {
            "totalSections": len(sections),
            "totalCourses": len(set(s["courseCode"] for s in sections)),
            "subjects": sorted(list(subjects)),
            "creditsRange": {
                "min": min(credits_values) if credits_values else 0,
                "max": max(credits_values) if credits_values else 0,
            },
        },
    }

    return result


def process_csv_to_json(
    file_paths: List[str],
    output_path: Optional[str] = None,
    version: str = "1.0.0",
    semester_id: str = "monsoon_2025",
    semester_name: str = "Monsoon Semester 2025",
) -> Dict[str, Any]:
    csv_data = merge_csv_files(file_paths)
    json_data = convert_to_json(csv_data, version, semester_id, semester_name)

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)

    return json_data
