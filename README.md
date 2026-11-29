# PeerLink — Algorithmic Peer Tutoring & Study Partner Matcher

**Course:** Computational Thinking and Programming (`2026CSAE100`) — Lecture Group `G26`  
**University:** Bennett University (School of Computer Science Engineering and Technology)  
**Faculty:** Dr. Hardeo Kumar Thakur  
**Academic Year:** 2026–27 | **Batch / Section:** B-60  
**Team Name:** PeerLink  

## Team Members & Ownership

| Member Name | Roll Number | Role | Owned Folder & Responsibility |
| :--- | :--- | :--- | :--- |
| **Aman Kumar Baibhav** | `S26CSEU2121` | Team Leader | `aman_data/` + `students.csv` — CSV Storage, OOP Models & Input Validation (`F1`, `F2`, `Act 4`, `Act 6`) |
| **Abhayjeet Tomar** | `S26CSEU2115` | Member | `abhayjeet_core/` + `README.md` — Set-Based 70/30 Matching Engine, Decision Tree & Analytics (`F3`, `F5`, `Act 5`, `Act 7`) |
| **Manendra Kumar Singh** | `S26CSEU2114` | Member | `manendra_ui/` + `main.py` — Localhost Student Web App (`http.server` + HTML/CSS/JS), Filters & `.txt` Export (`F4`, `F6`, `Act 3`, `UI`) |

## Project Structure

```text
PeerLink/
├── main.py                     # Localhost web app launcher
├── students.csv                # 10 starter student profiles (auto-seeded if missing)
├── README.md                   # Project overview & setup guide
├── aman_data/                  # Data persistence, OOP models, and input validator
│   ├── __init__.py
│   ├── models.py
│   ├── storage.py
│   └── validator.py
├── abhayjeet_core/             # Matching algorithm, decision tree, and analytics
│   ├── __init__.py
│   ├── matcher.py
│   └── analytics.py
├── manendra_ui/                # Localhost HTTP Web UI and formatted report exporter
│   ├── __init__.py
│   ├── exporter.py
│   ├── gui.py
│   └── web_ui.html
└── deliverables/               # Test verifier, Milestone 2 report, slides, viva & git guides
```

## How to Run

No external packages are required — PeerLink uses **100% Python Standard Library** (`http.server`, `json`, `webbrowser`, `csv`, `os`, `datetime`).

1. Launch the localhost web application from the project folder (automatically opens in your browser at `http://127.0.0.1:8000`):
   ```bash
   python main.py
   ```
   *(On Windows systems using the Python Launcher, you can also run `py main.py`.)*

2. Run the automated verification test suite:
   ```bash
   python deliverables/verify_project.py
   ```

## Key Features (Milestone 2 Upgrades)

- **F1 — Persistent CSV Storage (`aman_data/storage.py`):** Loads student profiles into a dictionary keyed by ID for O(1) lookup, auto-recovers starter profiles if `students.csv` is missing or corrupted, and supports adding/deleting records.
- **F2 — OOP Models & Form Validation (`aman_data/models.py`, `validator.py`):** Clean `Student` and `MatchResult` classes plus sequential validation rejecting blank/invalid IDs, all-digit names, empty fields, and overlapping strong/weak subjects.
- **F3 — Algorithmic 70/30 Compatibility Matcher (`abhayjeet_core/matcher.py`):** Uses set intersections (`&`) for bidirectional subject tutoring and mutual free slots, fixes Milestone 1's combined cap bug and zero-subject false match bug, applies an explicit Decision Tree (`Top Match`, `Good Match`, `Partial Match`, `Schedule Conflict`), and ranks matches using selection sort.
- **F4 — Localhost Student Web App (`manendra_ui/gui.py`, `web_ui.html`):** Serves a clean 4-page browser app at `http://127.0.0.1:8000` with a `"Viewing as:"` student switcher, *My Matches* (subject filter, `"Only free at same time"` toggle, 70/30 match rows), *Browse Classmates*, *Create Profile*, and *Batch Trends*.
- **F5 — Cohort Analytics & Insights (`abhayjeet_core/analytics.py`):** Computes subject tutor supply vs. learner demand, busiest campus slots, conflict-free match coverage, and 4 plain-English takeaways rendered on the *Batch Trends* page with supply/demand tables and free-slot bars.
- **F6 — Formatted Report Export (`manendra_ui/exporter.py`):** Saves ranked match recommendations and score breakdowns to `PeerLink_Report_<ID>.txt`.
