"""CSV persistence and dictionary-based storage for PeerLink student profiles."""

import csv
from aman_data.models import Student

# Fixed tuple schema for CSV columns (prevents accidental column changes).
FIELDNAMES = ("id", "name", "strong", "weak", "slots")

# Starter dataset used to auto-seed students.csv if missing or corrupted.
STARTER_PROFILES = (
    ("S101", "Aman", "Python;Maths", "Data Structures;Electronics", "Mon_16;Tue_18;Sat_10"),
    ("S102", "Abhayjeet", "Data Structures;Web Dev", "Python;Physics", "Tue_18;Sat_10;Sun_11"),
    ("S103", "Manendra", "Electronics;Physics", "Maths;Python", "Mon_16;Wed_14"),
    ("S104", "Rohan", "Maths;Web Dev", "Electronics;Physics", "Fri_17;Sun_14"),
    ("S105", "Priya", "Python;Physics", "Data Structures;Web Dev", "Tue_18;Wed_14;Sat_10"),
    ("S106", "Kabir", "Data Structures;Maths", "Physics;Electronics", "Mon_16;Sat_10;Sun_11"),
    ("S107", "Ananya", "Web Dev;Electronics", "Maths;Data Structures", "Tue_18;Fri_17"),
    ("S108", "Vikram", "Physics;Python", "Web Dev", "Wed_14;Sun_11"),
    ("S109", "Neha", "Electronics", "Python;Maths", "Thu_20"),
    ("S110", "Arjun", "Biology", "History", "Sun_22"),
)


def normalize_item(item_text):
    """Normalize casing cleanly while keeping time-slot tags like Mon_16 intact."""
    cleaned = item_text.strip()
    if cleaned == "":
        return ""

    # Slot tags use an underscore (e.g. Mon_16): capitalize day part, keep hour part.
    if "_" in cleaned:
        parts = cleaned.split("_", 1)
        day_part = parts[0].strip().capitalize()
        time_part = parts[1].strip()
        if time_part != "":
            return day_part + "_" + time_part
        return day_part

    # Subject names use title case so "python" and "PYTHON" both become "Python".
    return cleaned.title()


def parse_items(raw_text):
    """Split ';' or ',' separated text into a normalized Python set."""
    if raw_text is None:
        return set()

    # Accept commas as separators too so users can type either ',' or ';' in forms.
    unified_text = raw_text.replace(",", ";")
    parts = unified_text.split(";")
    items = set()

    for part in parts:
        normalized = normalize_item(part)
        if normalized != "":
            items.add(normalized)

    return items


def build_starter_students():
    """Create a dictionary of starter Student objects keyed by Student ID."""
    students = {}
    for row in STARTER_PROFILES:
        sid = row[0]
        name = row[1]
        strong = parse_items(row[2])
        weak = parse_items(row[3])
        slots = parse_items(row[4])
        students[sid] = Student(sid, name, strong, weak, slots)
    return students


def save_students(students_dict, filepath):
    """Save all Student objects from the dictionary into students.csv sorted by ID."""
    sorted_ids = sorted(students_dict.keys())
    with open(filepath, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        for sid in sorted_ids:
            student = students_dict[sid]
            writer.writerow(student.to_csv_row())


def load_students(filepath):
    """Load students from CSV into a dict keyed by ID; auto-seed if missing/broken."""
    students = {}
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames is None:
                raise KeyError("CSV header is missing.")

            for required_col in FIELDNAMES:
                if required_col not in reader.fieldnames:
                    raise KeyError("Missing required column: " + required_col)

            for row in reader:
                raw_id = row["id"]
                if raw_id is None:
                    continue
                sid = raw_id.strip().upper()
                if sid == "":
                    continue

                name = row["name"].strip()
                strong = parse_items(row["strong"])
                weak = parse_items(row["weak"])
                slots = parse_items(row["slots"])
                students[sid] = Student(sid, name, strong, weak, slots)

        if len(students) == 0:
            raise KeyError("CSV file contains zero student rows.")

    except (FileNotFoundError, KeyError, csv.Error):
        # Recover gracefully by recreating starter profiles so the app never crashes.
        students = build_starter_students()
        save_students(students, filepath)

    return students


def add_student(students_dict, student, filepath):
    """Add a new Student to the dictionary and persist to CSV."""
    if student.id in students_dict:
        raise ValueError("Student ID '" + student.id + "' already exists.")

    students_dict[student.id] = student
    save_students(students_dict, filepath)


def delete_student(students_dict, student_id, filepath):
    """Delete an existing Student by ID from the dictionary and update CSV."""
    clean_id = student_id.strip().upper()
    if clean_id not in students_dict:
        raise KeyError("Student ID '" + clean_id + "' was not found.")

    del students_dict[clean_id]
    save_students(students_dict, filepath)
