"""
storage.py
Constants and all data handling for the member list:
loading and saving members.txt, CRUD operations, status check, and revenue.
"""
from datetime import date, timedelta

FILENAME = "members.txt"
DELIMITER = "|"

# Order of the fields on each line of members.txt (tuple: must not change while running)
FIELDS = ("member_id", "name", "contact", "email", "membership_type",
          "start_date", "expiry_date", "payment_status")

MEMBERSHIP_TYPES = ("Basic", "Premium", "VIP")
PAYMENT_STATUSES = ("Paid", "Unpaid")

PLANS = {
    "Basic": {"days": 30, "price": 100},
    "Premium": {"days": 90, "price": 250},
    "VIP": {"days": 365, "price": 750},
}

# The list of member dictionaries kept in memory while the program runs
_members = []


def _is_valid_date(text):
    """True if text is a date written as YYYY-MM-DD."""
    try:
        date.fromisoformat(text)
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------- file handling

def load_members():
    """
    Read members.txt into the member list.
    Returns a tuple: (list of member dictionaries, number of skipped lines).
    A missing file gives an empty list. Malformed lines are skipped and counted.
    """
    _members.clear()
    skipped = 0
    seen_ids = set()
    try:
        with open(FILENAME, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line == "":
                    continue                      # ignore blank lines
                fields = line.split(DELIMITER)
                if len(fields) != len(FIELDS):
                    skipped += 1                  # wrong number of fields
                    continue
                member = dict(zip(FIELDS, fields))
                if (member["membership_type"] not in MEMBERSHIP_TYPES
                        or member["payment_status"] not in PAYMENT_STATUSES
                        or not _is_valid_date(member["start_date"])
                        or not _is_valid_date(member["expiry_date"])
                        or member["member_id"] in seen_ids):
                    skipped += 1                  # bad value or duplicate ID
                    continue
                seen_ids.add(member["member_id"])
                _members.append(member)
    except FileNotFoundError:
        pass                                      # first run: no file yet
    return _members, skipped


def save_members():
    """
    Write the whole member list to members.txt, one member per line.
    Returns True on success, False if the file cannot be written.
    """
    try:
        with open(FILENAME, "w", encoding="utf-8") as file:
            for member in _members:
                line = DELIMITER.join(str(member[field]) for field in FIELDS)
                file.write(line + "\n")
        return True
    except PermissionError:
        return False


# ------------------------------------------------------------------------- CRUD

def get_all_members():
    """Return a copy of the member list."""
    return list(_members)


def find_member(member_id):
    """Return the member dictionary with this ID, or None."""
    for member in _members:
        if member["member_id"] == member_id:
            return member
    return None


def email_exists(email, ignore_id=None):
    """True if another member (not ignore_id) already uses this email."""
    for member in _members:
        if member["email"].lower() == email.lower() and member["member_id"] != ignore_id:
            return True
    return False


def add_member(member_id, name, contact, email, membership_type, payment_status):
    """Create a new member (dates are calculated) and save. Returns True/False."""
    start = date.today()
    expiry = start + timedelta(days=PLANS[membership_type]["days"])
    _members.append({
        "member_id": member_id,
        "name": name,
        "contact": contact,
        "email": email,
        "membership_type": membership_type,
        "start_date": start.isoformat(),
        "expiry_date": expiry.isoformat(),
        "payment_status": payment_status,
    })
    saved = save_members()
    if not saved:
        _members.pop()                            # undo, so memory matches the file
    return saved


def update_member(member_id, name, contact, email, membership_type, payment_status):
    """
    Edit an existing member and save. Returns True/False.
    If the membership level changes, the expiry date is recalculated from the start date.
    """
    member = find_member(member_id)
    if member is None:
        return False
    # copy, so we can undo if saving fails
    old_values = dict(member)

    member["name"] = name
    member["contact"] = contact
    member["email"] = email
    member["payment_status"] = payment_status
    if membership_type != member["membership_type"]:
        member["membership_type"] = membership_type
        start = date.fromisoformat(member["start_date"])
        new_expiry = start + timedelta(days=PLANS[membership_type]["days"])
        member["expiry_date"] = new_expiry.isoformat()

    if not save_members():
        member.clear()
        # undo, so memory matches the file
        member.update(old_values)
        return False
    return True


def delete_member(member_id):
    """Remove a member and save. Returns True/False."""
    member = find_member(member_id)
    if member is None:
        return False
    index = _members.index(member)
    _members.pop(index)
    if not save_members():
        # undo, so memory matches the file
        _members.insert(index, member)
        return False
    return True


def search_members(keyword):
    """Return members whose name or ID contains the keyword (not case-sensitive)."""
    keyword = keyword.strip().lower()
    return [m for m in _members
            if keyword in m["name"].lower() or keyword in m["member_id"].lower()]


# ------------------------------------------------------------ status and revenue

def get_status(member):
    """'Active' if the expiry date is today or later, otherwise 'Expired'."""
    expiry = date.fromisoformat(member["expiry_date"])
    return "Active" if expiry >= date.today() else "Expired"


def total_revenue():
    """Add up the plan price of every member whose payment status is Paid."""
    return sum(PLANS[m["membership_type"]]["price"]
               for m in _members if m["payment_status"] == "Paid")
