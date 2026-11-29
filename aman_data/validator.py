"""Sequential input validation for the PeerLink Add Profile form."""

from aman_data.storage import parse_items


def validate_student_input(student_id, name, strong_text, weak_text, slots_text):
    """Check all form inputs and return (True, '', cleaned_data) or (False, error, None)."""
    clean_id = student_id.strip().upper()
    if clean_id == "":
        return (False, "Student ID cannot be empty.", None)
    if not clean_id.isalnum():
        return (False, "Student ID must contain only letters and numbers (e.g., S111).", None)

    clean_name = name.strip()
    if clean_name == "":
        return (False, "Student Name cannot be empty.", None)
    name_no_spaces = clean_name.replace(" ", "")
    if name_no_spaces.isdigit():
        return (False, "Student Name cannot consist only of digits.", None)

    strong_set = parse_items(strong_text)
    if len(strong_set) == 0:
        return (False, "Please enter at least one Strong Subject.", None)

    weak_set = parse_items(weak_text)
    if len(weak_set) == 0:
        return (False, "Please enter at least one Weak Subject.", None)

    slots_set = parse_items(slots_text)
    if len(slots_set) == 0:
        return (False, "Please enter at least one Free Slot (e.g., Mon_16; Tue_18).", None)

    # Reject profiles where a student claims to be both strong and weak in the same subject.
    overlap = strong_set & weak_set
    if len(overlap) > 0:
        overlap_list = sorted(overlap)
        overlap_text = ", ".join(overlap_list)
        return (
            False,
            "Same subject cannot be in both Strong and Weak lists: " + overlap_text,
            None,
        )

    cleaned_data = {
        "id": clean_id,
        "name": clean_name,
        "strong": strong_set,
        "weak": weak_set,
        "slots": slots_set,
    }
    return (True, "", cleaned_data)
