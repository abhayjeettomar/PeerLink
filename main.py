"""Minimal entry point that starts the PeerLink localhost web server and opens the browser."""

import os
from manendra_ui.gui import PeerLinkApp


def main():
    """Locate students.csv beside main.py and launch the PeerLink browser app."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "students.csv")

    app = PeerLinkApp(csv_path)
    app.start(open_browser=True)


if __name__ == "__main__":
    main()
