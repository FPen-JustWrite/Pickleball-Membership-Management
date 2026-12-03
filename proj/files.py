"""
files.py
Extra file operations: activity log, timestamped backup, and text report.
(Loading and saving the member data itself is done in storage.py.)
"""
import shutil
from datetime import datetime

import storage

LOG_FILENAME = "activity.log"
REPORT_FILENAME = "membership_report.txt"


def log_action(message):
    """Append a timestamped line to activity.log ("a" mode keeps the old lines)."""
    try:
        with open(LOG_FILENAME, "a", encoding="utf-8") as file:
            file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} - {message}\n")
    except OSError:
        pass                                      # a logging problem must never crash the program


def backup_data():
    """
    Copy members.txt to a timestamped backup file.
    Returns the backup file name, or None if the copy failed
    (for example, there is no members.txt yet).
    """
    backup_name = f"backup_members_{datetime.now():%Y%m%d_%H%M%S}.txt"
    try:
        shutil.copy(storage.FILENAME, backup_name)
        return backup_name
    except OSError:
        return None


def export_report(filename=REPORT_FILENAME):
    """
    Write a summary report to a text file ("w" mode replaces the previous report).
    Returns True on success, False if the file cannot be written.
    """
    members = storage.get_all_members()
    active = sum(1 for m in members if storage.get_status(m) == "Active")
    paid = sum(1 for m in members if m["payment_status"] == "Paid")
    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write("PICKLEBALL MEMBERSHIP REPORT\n")
            file.write(f"Generated: {datetime.now():%Y-%m-%d %H:%M}\n\n")
            file.write(f"Total members: {len(members)}\n")
            file.write(f"Active: {active}\n")
            file.write(f"Expired: {len(members) - active}\n\n")
            file.write("Members per level:\n")
            for level in storage.MEMBERSHIP_TYPES:
                count = sum(
                    1 for m in members if m["membership_type"] == level)
                file.write(f"  {level}: {count}\n")
            file.write(f"\nPaid members: {paid}\n")
            file.write(
                f"Total revenue (Paid members): {storage.total_revenue()}\n")
        return True
    except OSError:
        return False
