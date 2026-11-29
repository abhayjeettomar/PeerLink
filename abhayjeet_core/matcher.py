"""Core peer-matching algorithm, decision tree classifier, and ranking sort."""

from aman_data.models import MatchResult

# Scoring weights and classification cutoffs (easy to adjust during live review).
SUBJECT_POINTS = 35
MAX_SUBJECT_SCORE = 70
SLOT_POINTS = 15
MAX_SLOT_SCORE = 30
TOP_MATCH_SCORE = 85
GOOD_MATCH_SCORE = 50


def classify_match(total_score, common_slots_count):
    """Decision Tree: classify a valid academic pair into a clear match tier."""
    # Check schedule overlap first so a high academic score never hides a timetable clash.
    if common_slots_count == 0:
        return "Schedule Conflict"
    elif total_score >= TOP_MATCH_SCORE:
        return "Top Match"
    elif total_score >= GOOD_MATCH_SCORE:
        return "Good Match"
    else:
        return "Partial Match"


def calculate_compatibility(target, peer):
    """Compute 70/30 academic and schedule compatibility between target and peer."""
    # Use set intersection (&) to find mutual teaching opportunities in O(min(|A|, |B|)).
    can_teach = target.strong & peer.weak
    can_learn = peer.strong & target.weak
    total_subject_matches = len(can_teach) + len(can_learn)

    # Fix Milestone 1 Bug #2: never match pairs with zero academic complementarity.
    if total_subject_matches == 0:
        return None

    exchanges = []
    for subject in sorted(can_teach):
        exchanges.append(target.name + " teaches " + subject)
    for subject in sorted(can_learn):
        exchanges.append(peer.name + " teaches " + subject)

    common_slots_set = target.slots & peer.slots
    common_slots = sorted(common_slots_set)

    # Fix Milestone 1 Bug #1: cap academic score at 70 and free-slot score at 30 separately.
    subject_score = min(total_subject_matches * SUBJECT_POINTS, MAX_SUBJECT_SCORE)
    slot_score = min(len(common_slots) * SLOT_POINTS, MAX_SLOT_SCORE)
    total_score = subject_score + slot_score

    status = classify_match(total_score, len(common_slots))
    return MatchResult(
        peer,
        total_score,
        subject_score,
        slot_score,
        exchanges,
        common_slots,
        status,
    )


def sort_matches_descending(matches):
    """Sort MatchResult objects by highest score, breaking ties by more mutual slots."""
    total_items = len(matches)
    for i in range(total_items):
        best_index = i
        for j in range(i + 1, total_items):
            candidate = matches[j]
            current_best = matches[best_index]
            if candidate.score > current_best.score:
                best_index = j
            elif candidate.score == current_best.score:
                if len(candidate.common_slots) > len(current_best.common_slots):
                    best_index = j
                elif len(candidate.common_slots) == len(current_best.common_slots):
                    if candidate.peer.id < current_best.peer.id:
                        best_index = j

        if best_index != i:
            temp = matches[i]
            matches[i] = matches[best_index]
            matches[best_index] = temp

    return matches


def find_matches(students_dict, target_id, subject_filter="All", hide_conflicts=False):
    """Find and rank compatible study partners for target_id with optional filters."""
    clean_id = target_id.strip().upper()
    if clean_id == "":
        raise ValueError("Please enter or select a Student ID.")
    if clean_id not in students_dict:
        raise KeyError("Student ID '" + clean_id + "' was not found.")

    target = students_dict[clean_id]
    clean_filter = subject_filter.strip()
    matches = []

    for peer_id in students_dict:
        if peer_id == clean_id:
            continue

        peer = students_dict[peer_id]
        result = calculate_compatibility(target, peer)
        if result is None:
            continue

        if hide_conflicts and len(result.common_slots) == 0:
            continue

        if clean_filter != "" and clean_filter.lower() != "all":
            matched_subjects = (target.strong & peer.weak) | (peer.strong & target.weak)
            has_subject = False
            for subj in matched_subjects:
                if subj.lower() == clean_filter.lower():
                    has_subject = True
                    break
            if not has_subject:
                continue

        matches.append(result)

    sort_matches_descending(matches)
    return (target, matches)


def get_all_subjects(students_dict):
    """Return a sorted list of all unique strong and weak subjects across the cohort."""
    subject_set = set()
    for sid in students_dict:
        student = students_dict[sid]
        for subj in student.strong:
            subject_set.add(subj)
        for subj in student.weak:
            subject_set.add(subj)
    return sorted(subject_set)
