"""OOP data models for PeerLink students and compatibility match results."""


class Student:
    """Represents a student profile with strong subjects, weak subjects, and free slots."""

    def __init__(self, student_id, name, strong_subjects, weak_subjects, free_slots):
        self.id = student_id.strip().upper()
        self.name = name.strip()
        self.strong = set(strong_subjects)
        self.weak = set(weak_subjects)
        self.slots = set(free_slots)

    def to_csv_row(self):
        """Convert this Student object into a dictionary for csv.DictWriter."""
        strong_text = ";".join(sorted(self.strong))
        weak_text = ";".join(sorted(self.weak))
        slots_text = ";".join(sorted(self.slots))
        return {
            "id": self.id,
            "name": self.name,
            "strong": strong_text,
            "weak": weak_text,
            "slots": slots_text,
        }

    def __str__(self):
        return self.id + " - " + self.name


class MatchResult:
    """Stores the compatibility breakdown between a target student and one peer."""

    def __init__(self, peer, score, subject_score, slot_score, exchanges, common_slots, status):
        self.peer = peer
        self.score = score
        self.subject_score = subject_score
        self.slot_score = slot_score
        self.exchanges = exchanges
        self.common_slots = common_slots
        self.status = status
