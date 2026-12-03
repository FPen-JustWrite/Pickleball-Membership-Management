"""Backup, text report, and activity log features."""
from datetime import datetime
from pathlib import Path
import storage

BACKUP_FILE = Path(__file__).with_name("members_backup.txt")
REPORT_FILE = Path(__file__).with_name("members_report.txt")
LOG_FILE = Path(__file__).with_name("activity_log.txt")


def log_activity(message):
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} - {message}\n")


def create_backup():
    with open(BACKUP_FILE, "w", encoding="utf-8") as file:
        for member in storage.get_all_members():
            file.write(storage.DELIMITER.join(
                member[f] for f in storage.FIELDS) + "\n")
    log_activity("Created a member-data backup.")
    return str(BACKUP_FILE)


def export_report():
    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        file.write("PICKLEBALL MEMBERSHIP REPORT\n")
        file.write(f"Generated: {datetime.now():%Y-%m-%d %H:%M}\n")
        file.write("=" * 70 + "\n")
        members = storage.get_all_members()
        if not members:
            file.write("No member records found.\n")
        for m in members:
            file.write(
                f"ID: {m['member_id']} | Name: {m['name']} | Contact: {m['contact']} | Email: {m['email']}\n"
                f"Plan: {m['membership_type']} | Start: {m['start_date']} | Expiry: {m['expiry_date']} | "
                f"Payment: {m['payment_status']} | Status: {storage.membership_status(m)}\n"
            )
            file.write("-" * 70 + "\n")
        file.write(
            f"Total paid-membership revenue: PHP {storage.total_revenue():,.2f}\n")
    log_activity("Exported a member report.")
    return str(REPORT_FILE)
