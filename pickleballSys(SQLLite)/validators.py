"""Validation rules for member details."""
import re
import storage


def validate_member(data, existing_id=None):
    required = ("name", "contact", "email",
                "membership_type", "payment_status")
    for field in required:
        if not str(data.get(field, "")).strip():
            return f"{field.replace('_', ' ').title()} is required."

    name = str(data["name"]).strip()
    contact = str(data["contact"]).strip()
    email = str(data["email"]).strip().lower()

    if not any(character.isalpha() for character in name) or not all(
        character.isalpha() or character.isspace() for character in name
    ):
        return "Name must contain alphabets only (spaces between names are allowed)."

    if any("|" in value for value in (name, contact, email)):
        return "The | character cannot be used in member details."

    if not re.fullmatch(r"[0-9]{11}", contact):
        return "Contact number must contain exactly 11 digits."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Enter a valid email address."

    if data["membership_type"] not in storage.MEMBERSHIP_TYPES:
        return "Choose a valid membership type."

    if data["payment_status"] not in ("Paid", "Unpaid"):
        return "Payment status must be Paid or Unpaid."

    for member in storage.get_all_members():
        # SQLite returns member_id as an integer, while the GUI passes it as text.
        # Convert both IDs to strings so the current member is excluded during updates.
        same_member = existing_id is not None and str(
            member["member_id"]) == str(existing_id)
        if not same_member and member["email"].strip().lower() == email:
            return "That email address is already registered."
    return ""
