"""Localhost Web UI Server for PeerLink (Features F4 & F6, Activity 3 & UI)."""

from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer
import json
import os
import socket
import threading
import webbrowser

from abhayjeet_core.analytics import generate_insights
from abhayjeet_core.matcher import find_matches
from abhayjeet_core.matcher import get_all_subjects
from aman_data.models import Student
from aman_data.storage import add_student
from aman_data.storage import delete_student
from aman_data.storage import load_students
from aman_data.validator import validate_student_input
from manendra_ui.exporter import export_match_report


def serialize_student(student):
    """Convert a Student object into a plain JSON-friendly dictionary."""
    return {
        "id": student.id,
        "name": student.name,
        "strong": sorted(student.strong),
        "weak": sorted(student.weak),
        "slots": sorted(student.slots),
    }


def serialize_match(match_result, rank):
    """Convert a MatchResult object into a plain JSON-friendly dictionary."""
    return {
        "rank": rank,
        "peer": serialize_student(match_result.peer),
        "score": match_result.score,
        "subject_score": match_result.subject_score,
        "slot_score": match_result.slot_score,
        "exchanges": list(match_result.exchanges),
        "common_slots": list(match_result.common_slots),
        "status": match_result.status,
    }


def find_available_port(start_port=8000):
    """Pick start_port if free, otherwise scan upward for an available localhost port."""
    port = start_port
    while port < start_port + 25:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(("127.0.0.1", port))
            sock.close()
            return port
        except OSError:
            sock.close()
            port = port + 1
    return start_port


class PeerLinkWebHandler(BaseHTTPRequestHandler):
    """Handles HTML page delivery and JSON API requests for PeerLink."""

    def send_json(self, status_code, payload):
        """Write a JSON response with proper headers."""
        body_bytes = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body_bytes)

    def read_json_body(self):
        """Read and parse the JSON body from a POST request."""
        length_header = self.headers.get("Content-Length", "0")
        content_length = int(length_header)
        if content_length <= 0:
            return {}
        raw_bytes = self.rfile.read(content_length)
        return json.loads(raw_bytes.decode("utf-8"))

    def do_GET(self):
        """Serve the main HTML app or return current students and analytics state."""
        app = self.server.app_controller
        if self.path == "/" or self.path == "/index.html":
            html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web_ui.html")
            with open(html_path, "r", encoding="utf-8") as html_file:
                html_bytes = html_file.read().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html_bytes)
            return

        if self.path == "/api/state":
            self.send_json(200, app.get_state_payload())
            return

        self.send_json(404, {"ok": False, "error": "Endpoint not found."})

    def do_POST(self):
        """Route POST API requests to the PeerLinkApp controller."""
        app = self.server.app_controller
        try:
            data = self.read_json_body()
        except ValueError:
            self.send_json(400, {"ok": False, "error": "Invalid JSON request body."})
            return

        if self.path == "/api/matches":
            result = app.handle_find_matches(data)
            self.send_json(result[0], result[1])
            return

        if self.path == "/api/students":
            result = app.handle_add_student(data)
            self.send_json(result[0], result[1])
            return

        if self.path == "/api/students/delete":
            result = app.handle_delete_student(data)
            self.send_json(result[0], result[1])
            return

        if self.path == "/api/export":
            result = app.handle_export_report(data)
            self.send_json(result[0], result[1])
            return

        if self.path == "/api/reload":
            app.reload_from_csv()
            self.send_json(200, app.get_state_payload())
            return

        self.send_json(404, {"ok": False, "error": "Endpoint not found."})


class PeerLinkApp:
    """Controller connecting CSV storage, core matching/analytics, and localhost Web UI."""

    def __init__(self, csv_path="students.csv", port=8000):
        self.csv_path = csv_path
        self.base_dir = os.path.dirname(os.path.abspath(csv_path))
        self.port = port
        self.students = load_students(self.csv_path)

    def reload_from_csv(self):
        """Reload all student profiles cleanly from students.csv."""
        self.students = load_students(self.csv_path)

    def get_state_payload(self):
        """Build the complete JSON state (students list, subjects, and insights)."""
        student_list = []
        sorted_ids = sorted(self.students.keys())
        for sid in sorted_ids:
            student_list.append(serialize_student(self.students[sid]))

        subjects = get_all_subjects(self.students)
        insights = generate_insights(self.students)

        return {
            "ok": True,
            "students": student_list,
            "subjects": subjects,
            "insights": insights,
        }

    def handle_find_matches(self, data):
        """Run core matching with filters and return HTTP status + JSON payload."""
        target_id = str(data.get("target_id", ""))
        subject_filter = str(data.get("subject_filter", "All"))
        hide_conflicts = bool(data.get("hide_conflicts", False))

        try:
            result_pair = find_matches(
                self.students,
                target_id,
                subject_filter,
                hide_conflicts,
            )
        except (ValueError, KeyError) as err:
            return (400, {"ok": False, "error": str(err)})

        target = result_pair[0]
        matches = result_pair[1]
        serialized_matches = []
        rank = 1
        for match in matches:
            serialized_matches.append(serialize_match(match, rank))
            rank = rank + 1

        return (
            200,
            {
                "ok": True,
                "target": serialize_student(target),
                "matches": serialized_matches,
            },
        )

    def handle_add_student(self, data):
        """Validate form fields and persist a new student profile to CSV."""
        student_id = str(data.get("id", ""))
        name = str(data.get("name", ""))
        strong_text = str(data.get("strong", ""))
        weak_text = str(data.get("weak", ""))
        slots_text = str(data.get("slots", ""))

        validation = validate_student_input(
            student_id,
            name,
            strong_text,
            weak_text,
            slots_text,
        )
        is_valid = validation[0]
        error_msg = validation[1]
        cleaned = validation[2]

        if not is_valid:
            return (400, {"ok": False, "error": error_msg})

        new_student = Student(
            cleaned["id"],
            cleaned["name"],
            cleaned["strong"],
            cleaned["weak"],
            cleaned["slots"],
        )

        try:
            add_student(self.students, new_student, self.csv_path)
        except ValueError as err:
            return (400, {"ok": False, "error": str(err)})

        state = self.get_state_payload()
        state["message"] = "Added " + new_student.id + " (" + new_student.name + ") to students.csv."
        state["added_id"] = new_student.id
        return (200, state)

    def handle_delete_student(self, data):
        """Delete a student by ID from the dictionary and update students.csv."""
        student_id = str(data.get("id", ""))
        try:
            delete_student(self.students, student_id, self.csv_path)
        except KeyError as err:
            return (404, {"ok": False, "error": str(err)})

        state = self.get_state_payload()
        state["message"] = "Deleted student " + student_id.strip().upper() + "."
        return (200, state)

    def handle_export_report(self, data):
        """Export ranked match results to PeerLink_Report_<ID>.txt and return preview."""
        target_id = str(data.get("target_id", ""))
        subject_filter = str(data.get("subject_filter", "All"))
        hide_conflicts = bool(data.get("hide_conflicts", False))

        try:
            result_pair = find_matches(
                self.students,
                target_id,
                subject_filter,
                hide_conflicts,
            )
        except (ValueError, KeyError) as err:
            return (400, {"ok": False, "error": str(err)})

        target = result_pair[0]
        matches = result_pair[1]
        saved_path = export_match_report(target, matches, self.base_dir)
        with open(saved_path, "r", encoding="utf-8") as report_file:
            content = report_file.read()

        return (
            200,
            {
                "ok": True,
                "filename": os.path.basename(saved_path),
                "filepath": saved_path,
                "content": content,
            },
        )

    def start(self, open_browser=True):
        """Start the localhost HTTP server and open PeerLink in the default browser."""
        chosen_port = find_available_port(self.port)
        self.port = chosen_port
        server = ThreadingHTTPServer(("127.0.0.1", chosen_port), PeerLinkWebHandler)
        server.app_controller = self

        url = "http://127.0.0.1:" + str(chosen_port)
        print("PeerLink Web App running at: " + url)
        print("Press Ctrl+C in this terminal to stop the server.")

        if open_browser:
            timer = threading.Timer(0.4, webbrowser.open, args=(url,))
            timer.daemon = True
            timer.start()

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down PeerLink server...")
        finally:
            server.server_close()
