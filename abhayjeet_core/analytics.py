"""Cohort analytics and plain-English data storytelling for PeerLink."""

from abhayjeet_core.matcher import find_matches


def get_subject_stats(students_dict):
    """Count tutors (strong) and learners (weak) per subject, sorted by learner demand."""
    tutor_counts = {}
    learner_counts = {}
    all_subjects = set()

    for sid in students_dict:
        student = students_dict[sid]
        for subj in student.strong:
            all_subjects.add(subj)
            if subj in tutor_counts:
                tutor_counts[subj] = tutor_counts[subj] + 1
            else:
                tutor_counts[subj] = 1

        for subj in student.weak:
            all_subjects.add(subj)
            if subj in learner_counts:
                learner_counts[subj] = learner_counts[subj] + 1
            else:
                learner_counts[subj] = 1

    stats = []
    for subj in sorted(all_subjects):
        if subj in tutor_counts:
            tutors = tutor_counts[subj]
        else:
            tutors = 0

        if subj in learner_counts:
            learners = learner_counts[subj]
        else:
            learners = 0

        gap = learners - tutors
        stats.append({
            "subject": subj,
            "tutors": tutors,
            "learners": learners,
            "gap": gap,
        })

    # Sort descending by learner demand, then larger tutor gap, then subject name.
    total = len(stats)
    for i in range(total):
        best_index = i
        for j in range(i + 1, total):
            cand = stats[j]
            best = stats[best_index]
            if cand["learners"] > best["learners"]:
                best_index = j
            elif cand["learners"] == best["learners"]:
                if cand["gap"] > best["gap"]:
                    best_index = j
                elif cand["gap"] == best["gap"]:
                    if cand["subject"] < best["subject"]:
                        best_index = j

        if best_index != i:
            temp = stats[i]
            stats[i] = stats[best_index]
            stats[best_index] = temp

    return stats


def get_slot_stats(students_dict):
    """Count how many students are free in each slot, sorted from busiest to quietest."""
    slot_counts = {}
    for sid in students_dict:
        student = students_dict[sid]
        for slot in student.slots:
            if slot in slot_counts:
                slot_counts[slot] = slot_counts[slot] + 1
            else:
                slot_counts[slot] = 1

    slot_list = []
    for slot in slot_counts:
        slot_list.append((slot, slot_counts[slot]))

    total = len(slot_list)
    for i in range(total):
        best_index = i
        for j in range(i + 1, total):
            cand = slot_list[j]
            best = slot_list[best_index]
            if cand[1] > best[1]:
                best_index = j
            elif cand[1] == best[1]:
                if cand[0] < best[0]:
                    best_index = j

        if best_index != i:
            temp = slot_list[i]
            slot_list[i] = slot_list[best_index]
            slot_list[best_index] = temp

    return slot_list


def generate_insights(students_dict):
    """Compute cohort summary metrics and 4 plain-English takeaways for Activity 7."""
    total_students = len(students_dict)
    subject_stats = get_subject_stats(students_dict)
    slot_stats = get_slot_stats(students_dict)

    # Measure how many students have at least one conflict-free study partner.
    matched_count = 0
    unmatched_ids = []
    for sid in sorted(students_dict.keys()):
        result_pair = find_matches(students_dict, sid, "All", True)
        matches = result_pair[1]
        if len(matches) > 0:
            matched_count = matched_count + 1
        else:
            unmatched_ids.append(sid)

    if total_students > 0:
        coverage_pct = round((matched_count / total_students) * 100, 1)
    else:
        coverage_pct = 0.0

    # Identify highest-demand subject(s) by learner count.
    highest_demand_names = []
    highest_demand_count = 0
    if len(subject_stats) > 0:
        highest_demand_count = subject_stats[0]["learners"]
        for row in subject_stats:
            if row["learners"] == highest_demand_count:
                highest_demand_names.append(row["subject"])

    # Identify biggest tutor shortage (gap = learners - tutors > 0).
    shortage_subjects = []
    max_gap = 0
    for row in subject_stats:
        if row["gap"] > max_gap:
            max_gap = row["gap"]
    if max_gap > 0:
        for row in subject_stats:
            if row["gap"] == max_gap:
                shortage_subjects.append(row)

    # Identify busiest campus study slot(s).
    busiest_slots = []
    busiest_slot_count = 0
    if len(slot_stats) > 0:
        busiest_slot_count = slot_stats[0][1]
        for item in slot_stats:
            if item[1] == busiest_slot_count:
                busiest_slots.append(item[0])

    # Build 4 clear, human-readable data storytelling takeaways.
    takeaways = []

    if total_students > 0:
        coverage_line = (
            "1. Match Coverage: "
            + str(matched_count)
            + " out of "
            + str(total_students)
            + " students ("
            + str(coverage_pct)
            + "%) have at least one conflict-free study partner."
        )
        if len(unmatched_ids) > 0:
            coverage_line = coverage_line + " Unmatched IDs: " + ", ".join(unmatched_ids) + "."
    else:
        coverage_line = "1. Match Coverage: No student profiles loaded yet."
    takeaways.append(coverage_line)

    if len(highest_demand_names) > 0:
        demand_line = (
            "2. Highest Learner Demand: "
            + ", ".join(highest_demand_names)
            + " ("
            + str(highest_demand_count)
            + " learners seeking help in each)."
        )
    else:
        demand_line = "2. Highest Learner Demand: No subject data available."
    takeaways.append(demand_line)

    if len(shortage_subjects) > 0:
        shortage_parts = []
        for row in shortage_subjects:
            if row["learners"] == 1:
                learner_word = "learner"
            else:
                learner_word = "learners"
            if row["tutors"] == 1:
                tutor_word = "tutor"
            else:
                tutor_word = "tutors"
            part = (
                row["subject"]
                + " ("
                + str(row["learners"])
                + " "
                + learner_word
                + " vs "
                + str(row["tutors"])
                + " "
                + tutor_word
                + ", gap +"
                + str(row["gap"])
                + ")"
            )
            shortage_parts.append(part)
        shortage_line = (
            "3. Biggest Tutor Shortage: "
            + "; ".join(shortage_parts)
            + " — extra peer tutors or revision sessions are needed here."
        )
    else:
        shortage_line = "3. Tutor Balance: Every requested subject currently has enough peer tutors."
    takeaways.append(shortage_line)

    if len(busiest_slots) > 0:
        if total_students > 0:
            slot_pct = round((busiest_slot_count / total_students) * 100, 1)
        else:
            slot_pct = 0.0
        slot_line = (
            "4. Busiest Campus Study Slot: "
            + ", ".join(busiest_slots)
            + " ("
            + str(busiest_slot_count)
            + " students free, "
            + str(slot_pct)
            + "% of cohort) — best window for group study."
        )
    else:
        slot_line = "4. Busiest Campus Study Slot: No free slot data available."
    takeaways.append(slot_line)

    return {
        "total_students": total_students,
        "matched_count": matched_count,
        "coverage_pct": coverage_pct,
        "unmatched_ids": unmatched_ids,
        "highest_demand": highest_demand_names,
        "highest_demand_count": highest_demand_count,
        "shortage_subjects": shortage_subjects,
        "busiest_slots": busiest_slots,
        "busiest_slot_count": busiest_slot_count,
        "subject_stats": subject_stats,
        "slot_stats": slot_stats,
        "takeaways": takeaways,
    }
