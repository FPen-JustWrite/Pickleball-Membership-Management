
from datetime import date, datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("members.txt")
DELIMITER = "|"
FIELDS = ("member_id", "name", "contact", "email", "membership_type",
          "start_date", "expiry_date", "payment_status")
MEMBERSHIP_TYPES = ("Basic", "Premium", "VIP")
PLANS = {
    "Basic": {"days": 30, "price": 100},
    "Premium": {"days": 90, "price": 250},
    "VIP": {"days": 365, "price": 750},
}
_members = []


def load_members():
    """Load valid eight-field records. Missing file means an empty member list."""
    global _members
    loaded = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for number, line in enumerate(file, 1):
                if not line.strip():
                    continue
                parts = line.rstrip("\n").split(DELIMITER)
                if len(parts) != len(FIELDS):
                    print(f"Skipping malformed record on line {number}.")
                    continue
                loaded.append(dict(zip(FIELDS, parts)))
    except FileNotFoundError:
        pass
    except PermissionError as error:
        raise OSError(
            "Cannot read members.txt. Check file permissions.") from error
    _members = loaded
    return get_all_members()


def save_members():
    """Save all records, one member per line."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for member in _members:
                file.write(DELIMITER.join(
                    str(member[f]) for f in FIELDS) + "\n")
    except OSError as error:
        raise OSError(f"Could not save member records: {error}") from error


def get_all_members():
    return [member.copy() for member in _members]


def get_member(member_id):
    for member in _members:
        if member["member_id"] == str(member_id):
            return member.copy()
    return None


def add_member(member):
    member_id = str(member["member_id"])
    if any(m["member_id"] == member_id for m in _members):
        raise ValueError("That member ID already exists.")
    _members.append({field: str(member[field]) for field in FIELDS})
    save_members()
    return member_id


def update_member(member_id, updated_data):
    for index, old in enumerate(_members):
        if old["member_id"] == str(member_id):
            updated = old.copy()
            for field in FIELDS:
                if field in updated_data:
                    updated[field] = str(updated_data[field])
            _members[index] = updated
            save_members()
            return True
    return False


def delete_member(member_id):
    for index, member in enumerate(_members):
        if member["member_id"] == str(member_id):
            del _members[index]
            save_members()
            return True
    return False


def next_member_id():
    ids = []
    for member in _members:
        try:
            ids.append(int(member["member_id"]))
        except ValueError:
            continue
    return str(max(ids, default=0) + 1)


def total_revenue():
    return sum(PLANS[m["membership_type"]]["price"] for m in _members
               if m["payment_status"] == "Paid" and m["membership_type"] in PLANS)


def membership_status(member):
    try:
        expiry = datetime.strptime(member["expiry_date"], "%Y-%m-%d").date()
        return "Active" if expiry >= date.today() else "Expired"
    except (KeyError, ValueError):
        return "Unknown"
