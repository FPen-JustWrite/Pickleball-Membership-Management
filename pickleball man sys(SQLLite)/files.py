"""SQLite backup, text report, and activity log features."""
from datetime import datetime
from pathlib import Path
import sqlite3
import storage

BACKUP_FILE = Path(__file__).with_name("members_backup.db")
REPORT_FILE = Path(__file__).with_name("members_report.txt")
LOG_FILE = Path(__file__).with_name("activity_log.txt")


def log_activity(message):
    """Append an activity message to the log file."""
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} - {message}\n")


def create_backup():
    """Create a separate SQLite database backup."""
    storage.initialize_database()
    with storage.get_connection() as source:
        with sqlite3.connect(BACKUP_FILE) as destination:
            source.backup(destination)
    log_activity("Created a SQLite member-database backup.")
    return str(BACKUP_FILE)


def export_report():
    """Export member details and revenue to a readable text report."""
    members = storage.get_all_members()
    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        file.write("PICKLEBALL MEMBERSHIP REPORT\n")
        file.write(f"Generated: {datetime.now():%Y-%m-%d %H:%M}\n")
        file.write("=" * 70 + "\n")
        if not members:
            file.write("No member records found.\n")
        for member in members:
            file.write(
                f"ID: {member['member_id']} | Name: {member['name']} | "
                f"Contact: {member['contact']} | Email: {member['email']}\n"
                f"Plan: {member['membership_type']} | "
                f"Start: {member['start_date']} | "
                f"Expiry: {member['expiry_date']} | "
                f"Payment: {member['payment_status']} | "
                f"Status: {storage.membership_status(member)}\n"
            )
            file.write("-" * 70 + "\n")
        file.write(
            f"Total paid-membership revenue: PHP {storage.total_revenue():,.2f}\n"
        )
    log_activity("Exported a member report.")
    return str(REPORT_FILE)
