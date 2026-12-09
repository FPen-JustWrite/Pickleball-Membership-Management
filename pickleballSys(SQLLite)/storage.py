"""SQLite database operations for the Pickleball Membership System."""
import sqlite3
from datetime import date, datetime
from pathlib import Path

DATABASE_FILE = Path(__file__).with_name("members.db")
FIELDS = (
    "member_id", "name", "contact", "email", "membership_type",
    "start_date", "expiry_date", "payment_status"
)
MEMBERSHIP_TYPES = ("Basic", "Premium", "VIP")
PLANS = {
    "Basic": {"days": 30, "price": 100},
    "Premium": {"days": 90, "price": 250},
    "VIP": {"days": 365, "price": 750},
}


def get_connection():
    """Open a connection to the SQLite database."""
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the members table if it does not already exist."""
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS members (
                member_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                contact TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE,
                membership_type TEXT NOT NULL
                    CHECK (membership_type IN ('Basic', 'Premium', 'VIP')),
                start_date TEXT NOT NULL,
                expiry_date TEXT NOT NULL,
                payment_status TEXT NOT NULL
                    CHECK (payment_status IN ('Paid', 'Unpaid'))
            )
        """)

        # Remove the email-only unique index added by older app versions.
        has_email_unique_constraint = False
        indexes = connection.execute("PRAGMA index_list(members)").fetchall()
        for index in indexes:
            if not index["unique"]:
                continue
            quoted_name = '"' + index["name"].replace('"', '""') + '"'
            columns = [
                row["name"] for row in connection.execute(
                    f"PRAGMA index_info({quoted_name})"
                )
            ]
            if columns == ["email"]:
                if index["origin"] == "c":
                    connection.execute(f"DROP INDEX {quoted_name}")
                else:
                    has_email_unique_constraint = True

        if has_email_unique_constraint:
            connection.execute("""
                CREATE TABLE members_without_email_unique (
                    member_id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    contact TEXT NOT NULL,
                    email TEXT NOT NULL COLLATE NOCASE,
                    membership_type TEXT NOT NULL
                        CHECK (membership_type IN ('Basic', 'Premium', 'VIP')),
                    start_date TEXT NOT NULL,
                    expiry_date TEXT NOT NULL,
                    payment_status TEXT NOT NULL
                        CHECK (payment_status IN ('Paid', 'Unpaid'))
                )
            """)
            connection.execute("""
                INSERT INTO members_without_email_unique
                SELECT member_id, name, contact, email, membership_type,
                       start_date, expiry_date, payment_status
                FROM members
            """)
            connection.execute("DROP TABLE members")
            connection.execute(
                "ALTER TABLE members_without_email_unique RENAME TO members"
            )


def load_members():
    """Initialize the database and return saved members."""
    initialize_database()
    return get_all_members()


def get_all_members():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM members ORDER BY member_id"
        ).fetchall()
    return [dict(row) for row in rows]


def get_member(member_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM members WHERE member_id = ?", (int(member_id),)
        ).fetchone()
    return dict(row) if row else None


def add_member(member):
    """Insert a member record into the database."""
    member = dict(member)
    member["email"] = str(member["email"]).strip().lower()
    try:
        with get_connection() as connection:
            connection.execute("""
                INSERT INTO members (
                    member_id, name, contact, email, membership_type,
                    start_date, expiry_date, payment_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, tuple(member[field] for field in FIELDS))
    except sqlite3.IntegrityError as error:
        message = str(error).lower()
        if "member_id" in message or "unique" in message:
            raise ValueError("That member ID already exists.") from error
        raise ValueError(f"Could not add member: {error}") from error
    return str(member["member_id"])


def update_member(member_id, updated_data):
    """Update an existing member record."""
    old = get_member(member_id)
    if old is None:
        return False
    updated = old.copy()
    for field in FIELDS:
        if field in updated_data:
            updated[field] = str(updated_data[field])
    updated["email"] = updated["email"].strip().lower()
    try:
        with get_connection() as connection:
            connection.execute("""
                UPDATE members
                SET name = ?, contact = ?, email = ?, membership_type = ?,
                    start_date = ?, expiry_date = ?, payment_status = ?
                WHERE member_id = ?
            """, (
                updated["name"], updated["contact"], updated["email"],
                updated["membership_type"], updated["start_date"],
                updated["expiry_date"], updated["payment_status"],
                int(member_id)
            ))
    except sqlite3.IntegrityError as error:
        raise ValueError(f"Could not update member: {error}") from error
    return True


def delete_member(member_id):
    """Delete a member by ID."""
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM members WHERE member_id = ?", (int(member_id),)
        )
    return cursor.rowcount > 0


def next_member_id():
    """Return the next available numeric member ID."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT COALESCE(MAX(member_id), 0) + 1 AS next_id FROM members"
        ).fetchone()
    return str(row["next_id"])


def total_revenue():
    """Calculate revenue from all memberships marked Paid."""
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT membership_type, COUNT(*) AS quantity
            FROM members
            WHERE payment_status = 'Paid'
            GROUP BY membership_type
        """).fetchall()
    return sum(
        PLANS[row["membership_type"]]["price"] * row["quantity"]
        for row in rows
    )


def membership_status(member):
    """Return Active, Expired, or Unknown from the expiry date."""
    try:
        expiry = datetime.strptime(member["expiry_date"], "%Y-%m-%d").date()
        return "Active" if expiry >= date.today() else "Expired"
    except (KeyError, ValueError, TypeError):
        return "Unknown"
