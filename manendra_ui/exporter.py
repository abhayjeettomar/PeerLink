"""Formatted plain-text study partner match report exporter (Feature F6)."""

import datetime
import os


def export_match_report(target, matches, folder="."):
    """Write a ranked study partner match report to PeerLink_Report_<ID>.txt."""
    filename = "PeerLink_Report_" + target.id + ".txt"
    filepath = os.path.join(folder, filename)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    strong_text = ", ".join(sorted(target.strong))
    weak_text = ", ".join(sorted(target.weak))
    slots_text = ", ".join(sorted(target.slots))

    with open(filepath, "w", encoding="utf-8") as report_file:
        report_file.write("========================================================================\n")
        report_file.write("              PEERLINK - STUDY PARTNER MATCH REPORT                     \n")
        report_file.write("========================================================================\n")
        report_file.write("Generated At   : " + timestamp + "\n")
        report_file.write("Target Student : " + target.id + " - " + target.name + "\n")
        report_file.write("Strong Subjects: " + strong_text + "\n")
        report_file.write("Weak Subjects  : " + weak_text + "\n")
        report_file.write("Free Slots     : " + slots_text + "\n")
        report_file.write("Total Matches  : " + str(len(matches)) + "\n")
        report_file.write("------------------------------------------------------------------------\n\n")

        if len(matches) == 0:
            report_file.write("No compatible study partners were found for the current filters.\n")
        else:
            rank = 1
            for match in matches:
                if len(match.common_slots) > 0:
                    slots_display = ", ".join(match.common_slots)
                else:
                    slots_display = "None (Schedule Conflict)"

                exchanges_display = "; ".join(match.exchanges)
                breakdown = (
                    "Academic "
                    + str(match.subject_score)
                    + "/70 + Slots "
                    + str(match.slot_score)
                    + "/30"
                )

                report_file.write(
                    "#"
                    + str(rank)
                    + " | "
                    + match.peer.name
                    + " ("
                    + match.peer.id
                    + ") | Score: "
                    + str(match.score)
                    + "/100 ["
                    + match.status
                    + "]\n"
                )
                report_file.write("    Score Breakdown : " + breakdown + "\n")
                report_file.write("    Subject Exchange: " + exchanges_display + "\n")
                report_file.write("    Mutual Slots    : " + slots_display + "\n\n")
                rank = rank + 1

        report_file.write("========================================================================\n")
        report_file.write("PeerLink | Bennett University | 2026CSAE100 Milestone 2\n")

    return filepath
