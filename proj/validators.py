"""
validators.py
Checks the administrator's input before anything is saved.
validate_member() returns a message for the first problem found,
or None if the input is valid.
"""
import storage
from storage import DELIMITER, MEMBERSHIP_TYPES, PAYMENT_STATUSES

MAX_NAME_LENGTH = 50
CONTACT_LENGTH = 11


def _is_valid_email(email):
    """Basic check: one @, something before it, and a dot inside the domain."""
    if " " in email or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    return (local != "" and "." in domain
            and not domain.startswith(".") and not domain.endswith("."))


def validate_member(member_id, name, contact, email,
                    membership_type, payment_status, is_update=False):
    """
    Check one member's input.
    is_update=False: the member ID must be new.
    is_update=True:  the member ID must already exist.
    """
    if member_id == "":
        return "Member ID cannot be empty."
    if not (member_id.isascii() and member_id.isdigit()):
        return "Member ID must contain digits only."

    exists = storage.find_member(member_id) is not None
    if is_update and not exists:
        return "Member ID not found. Select a member from the table to update."
    if not is_update and exists:
        return "Member ID already exists."

    if name == "":
        return "Name cannot be empty."
    if len(name) > MAX_NAME_LENGTH:
        return f"Name must be {MAX_NAME_LENGTH} characters or fewer."
    if DELIMITER in name or DELIMITER in email:
        return f"The {DELIMITER} character is not allowed in the name or email."

    if not (contact.isascii() and contact.isdigit() and len(contact) == CONTACT_LENGTH):
        return "Contact number must be exactly 11 digits."
    if not _is_valid_email(email):
        return "Email address is not valid."

    if membership_type not in MEMBERSHIP_TYPES:
        return "Please choose a membership level."
    if payment_status not in PAYMENT_STATUSES:
        return "Please choose a payment status."

    ignore_id = member_id if is_update else None
    if storage.email_exists(email, ignore_id):
        return "Email already exists."

    return None
