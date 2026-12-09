# Pickleball Membership Management System
## Technical Documentation – CS 26 Exam 3 (Weeks 6–7)


## 1. Project Information

| Field | Details |
|---|---|
| Project title | Pickleball Membership Management System |
| Student | Florenz Andrei C. Peñaruya|
| Course | CS 26 – Software Development Fundamentals |
| Examination | Exam 3 – Technical Documentation |
| Development tools | Python 3.13, VS Code, SQLite (`sqlite3`), PyQt6 |
| Submission date | 12/4/2026 |

## 2. System Overview, Objectives, and Requirements

### 2.1 Problem Description

Many small sports facilities still keep membership records on paper or in loose spreadsheets. This leads to duplicate or missing records, mistakes in expiry dates, and difficulty finding a member or knowing how much money paid memberships have brought in. The Pickleball Membership Management System is a desktop application that lets facility staff register players, assign a membership plan, track payment, and see whether each membership is still active, using a graphical interface backed by an SQLite database.

### 2.2 Intended Users

- **Facility Staff:** add, search, update, and delete member records, and export reports.
- **Store owner:** check membership status, total revenue from paid memberships, and create backups.

### 2.3 Objectives

1. Store member records in an SQLite database with constraints that reject invalid data.
2. Provide an interface that utilizes CRUD operations through a PyQt6 window.
3. Validate input before saving: required fields, alphabetic name, exactly 11 digits for the contact number, valid and unique email address, and valid plan and payment status.
4. Calculate each member's expiry date from the chosen plan, show whether the membership is Active or Expired, and compute total revenue from Paid memberships.
5. Provide database backup, report export, and activity logging functions.

### 2.4 Functional Requirements

| ID | Requirement | Illustrative implementation |
|---|---|---|
| FR-01 | Add a Member | The Add Member button validates the form and calls `storage.add_member()` |
| FR-02 | View member records | The table is populated using `storage.get_all_members()` |
| FR-03 | Search members | The search field filters the displayed records by member ID, name, or email |
| FR-04 | Update a selected member | The Update Selected button calls `storage.update_member()` after validation |
| FR-05 | Delete a selected member | The Delete Selected button asks for confirmation and calls `storage.delete_member()` |
| FR-06 | Calculate membership status | `storage.membership_status()` compares the expiry date with the current date |
| FR-07 | Track payment status | The form allows Paid or Unpaid; the database also checks these values |
| FR-08 | Calculate Revenue | `storage.total_revenue()` totals the fees of paid memberships grouped by plan |
| FR-09 | Back up the database | The Backup button calls `files.create_backup()` and creates a copy of the data |
| FR-10 | Export a Report | The Export Report button calls `files.export_report()` to create a text report. |
| FR-11 | 	Record activity | Add, update, delete, backup, and report actions append messages to an activity log |
| FR-12 | Display errors | PyQt message boxes for invalid input/database errors |

### 2.5 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Name, contact number, email, plan, and payment status | Validate values, generate dates and member ID, then insert a row | New member appears in the table |
| Search text | Filter records by ID, name, or email | Matching rows appear in the table |
| Selected member and edited form values | Validate the updated values and execute an SQL update | Updated member information appears |
| Selected member ID and delete confirmation | Execute a parameterized delete statement | Member is removed from the table and database |
| Membership expiry date | Compare expiry date with the current date | Active, Expired, or Unknown status |
| Paid membership records | Count paid records by plan and multiply by plan fees | Total paid-membership revenue |
| Backup or report command | Copy the SQLite database or write member details to a text file | Backup database or report file |

## 3. OOP Design

### 3.1 Class Structure

PyQt6 QMainWindow
       |
       | inheritance
       v
    MembershipApp(gui.py)
       └── calls validators.validate_member()
       └── calls storage functions(storage.py)
       |        └── SQLite database: members.db
       └── calls files functions
                └── activity_log.txt
                └── members_backup.db
                └── members_report.txt
main.py
  └── initializes the database through storage.load_members()
  └── starts the PyQt application through gui.run_app()

**Explanation:** MembershipApp manages the main window, its input controls, buttons, table, and event handlers. It assigns validation to validators.py, database operations to storage.py, and backup/report/log operations to files.py. This separation keeps the graphical interface from containing all database and file-handling code.

### 3.2 Class Responsibilities

| Class | Key attributes | Important methods | Responsibility |
|---|---|---|---|
| MembershipApp | `selected_id`, `name_input`, `contact_input`, `email_input`, `plan_input`, `payment_input`, `search_input`, `table`, `revenue_label` | `__init__()`, `build_interface()`, `make_member_data()`, `add_member()`, `update_member()`, `delete_member()`, `select_member()`, `clear_form()`, `refresh_table()`, `make_backup()`, `make_report()` | Builds the main PyQt window and handles user actions |
| storage | DATABASE_FILE, FIELDS, MEMBERSHIP_TYPES, PLANS | `get_connection()`, `initialize_database()`, `get_all_members()`, `get_member()`, `add_member()`, `update_member()`, `delete_member()`, `next_member_id()`, `total_revenue()`, `membership_status()` | Creates and accesses the SQLite database and performs membership operations |
| validators | Validation rules and imported storage module | `validate_member()` | Checks required fields, formats, allowed values, and email uniqueness |
| files | BACKUP_FILE, REPORT_FILE, LOG_FILE | `log_activity()`, `create_backup()`, `export_report()` | Creates backups, exports reports, and records activity. |
| main | Imported application modules | `main()` | 	Initializes the database and launches the GUI. |

### 3.3 Classes, Constructors, and Objects

A class defines the structure and behavior of objects. The MembershipApp class is the main application-defined class. Its constructor, `__init__()`, initializes the main window, sets its title and size, creates the interface, and loads the table data:

```python
class MembershipApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pickleball Membership Management System")
        self.resize(1180, 720)
        self.setMinimumSize(980, 600)
        self.selected_id = None
        self.build_interface()
        self.refresh_table()
```
The `super().__init__()` call initializes the inherited QMainWindow behavior. When `run_app()` executes window = `MembershipApp()`, it creates an object (instance) of the MembershipApp class. The object owns the form controls and methods used while the application is running.

### 3.4 Encapsulation

Encapsulation means organizing related data and operations within a class and controlling how those operations are used. In this application, the GUI state and event-handling methods are grouped inside MembershipApp. For example, `selected_id` records which member is selected, while `update_member()` uses that value to identify the database record to update.

The current code does not use Python's private-name convention such as `self.__selected_id` for these attributes. Therefore, the project demonstrates class-based organization, but it does not implement strict attribute hiding. The database operations are also grouped in the storage module and are called through its functions.

### 3.5 Inheritance
Inheritance is implemented in the GUI class:
```python
class MembershipApp(QMainWindow):
```
MembershipApp inherits from PyQt6's QMainWindow. This allows the application window to use existing window behavior, such as setting its title, resizing, setting a central widget, and displaying the window. The call to `super().__init__()` runs the parent class constructor. There are no additional custom subclasses in the reviewed application.

### 3.6 Polymorphism and Abstraction

Polymorphism allows objects of different classes to respond to the same method or interface in their own way. The reviewed project does not define multiple application classes that override the same custom method. Therefore, custom application-level polymorphism is not implemented in the current source.

PyQt itself provides inherited framework behavior, but that should not be presented as a custom polymorphic design in this project. A future enhancement could introduce separate member or membership-plan classes with a shared method implemented differently by each subclass; this is not part of the current implementation.

## 4. SQLite Database Design

### 4.1 Database Overview

**Database file:** `members.db`  
**Tables:** `members`

A product can appear in multiple sales records. Each sale refers to one product through `product_code`.

The database file is created in the same folder as storage.py. The `initialize_database()` function creates the members table if it does not already exist. The `main()` function calls storage.`load_members()` before starting the GUI; this initializes the database and retrieves the current records.

### 4.2 Data Dictionary

**Table: `members`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| member_id | 	INTEGER | PRIMARY KEY | Unique identifier for each member|
| name | TEXT | NOT NULL | Member's full name |
| contact | TEXT | NOT NULL | Member's contact number |
| email | TEXT | NOT NULL, COLLATE NOCASE | Member's email address; uniqueness is case-insensitive |
| membership_type | TEXT | NOT NULL, CHECK | Membership plan; only Basic, Premium, or VIP is allowed |
| start_date | TEXT | NOT NULL | Membership start date in YYYY-MM-DD format |
| expiry_date | TEXT | NOT NULL | Membership expiry date in YYYY-MM-DD format|
| payment_status | TEXT | NOT NULL, CHECK | Payment status; only Paid or Unpaid is allowed |

### 4.3 Creating Tables

```SQL
CREATE TABLE IF NOT EXISTS members (
    member_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    contact TEXT NOT NULL,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    membership_type TEXT NOT NULL
        CHECK (membership_type IN ('Basic', 'Premium', 'VIP')),
    start_date TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    payment_status TEXT NOT NULL
        CHECK (payment_status IN ('Paid', 'Unpaid'))
);
```

### 4.4 CRUD Operations

| Operation | Function | SQL Operation | Purpose |
|---|---|---|---|
| Create | `add_member(member)` | `INSERT INTO members ...` | Save a new member |
| Read | `get_all_members()` and `get_member(member_id)` | `SELECT ` | Retrieves all members or one selected member |
| Update | `update_member(member_id, updated_data)` | `UPDATE members ... WHERE member_id = ?` | Changes an existing member's details |
| Delete | `delete_member(member_id)` |`DELETE FROM members WHERE member_id = ?` | Removes a member record |

**Create:**

```python
connection.execute("""
    INSERT INTO members (
        member_id, name, contact, email, membership_type,
        start_date, expiry_date, payment_status
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", tuple(member[field] for field in FIELDS))
```
All values are passed through ? placeholders instead of being joined into the SQL text, which prevents SQL injection.


**Read:**

```python
def get_member(member_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM members WHERE member_id = ?", (int(member_id),)
        ).fetchone()
    return dict(row) if row else None
```

**Update:**

```python
connection.execute("""
    UPDATE members
    SET name = ?, contact = ?, email = ?, membership_type = ?,
        start_date = ?, expiry_date = ?, payment_status = ?
    WHERE member_id = ?
""", (updated["name"], updated["contact"], updated["email"],
      updated["membership_type"], updated["start_date"],
      updated["expiry_date"], updated["payment_status"], int(member_id)))
```

**Delete:**

```python
def delete_member(member_id):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM members WHERE member_id = ?", (int(member_id),)
        )
    return cursor.rowcount > 0
```
delete_member() returns True only if at least one row was deleted.


### 4.6 Parameterized Queries and Error Handling

The database functions use parameterized SQL statements with ? placeholders. This separates SQL commands from input values and helps prevent SQL injection through those values.

The code handles sqlite3.IntegrityError during member insertion and updating. The GUI also catches SQLite errors and displays message boxes for failed add, update, delete, backup, or report operations. Validation errors are displayed using warning message boxes.

### 4.7 Input Validation
The validate_member() function in validators.py checks the following:
- Required fields must not be blank.
- A name must contain alphabetic characters and spaces only, and must contain at least one alphabetic character.
- A contact number must contain exactly 11 digits.
- An email address must match the application's basic email pattern.
- The membership type must be Basic, Premium, or VIP.
- Payment status must be Paid or Unpaid.
- The | character is not allowed in the name, contact, or email.
- An email address must not already belong to another member.
The database also enforces non-null values, unique email addresses, and allowed membership/payment values through constraints.

***Verification note***: During review of the supplied validators.py, the duplicate-email comparison compares the database's integer member_id value with a string version of existing_id. This can cause an existing member's own email address to be treated as a duplicate during an update. This should be corrected by comparing normalized string forms of both IDs, then retested before submission.

## 5. PyQt GUI Design and Integration

### 5.1 Main Window

The program has one screen, the main window MembershipApp, which contains the form, the action buttons, the search box, the member table, and a revenue label. A single window was used because every task (add, update, delete, search, backup, report) works on the same list of members.

### 5.2 GUI Components

| PyQt component | Purpose |
|---|---|
| `QMainWindow` | Base class for the main application window |
| `QWidget` | Central widget that holds the main layout |
| `QGroupBox` | Groups the member input controls under Member Information |
| `QFormLayout` | Aligns field labels and input controls |
| `QLineEdit` | Accepts the name, contact number, email, and search text |
| `QComboBox` | Provides membership plan and payment-status choices |
| `QPushButton` | Performs add, update, delete, clear, backup, and report actions |
| `QTableWidget` | Displays member records in rows and columns |
| `QTableWidgetItem` | Displays individual values in the member table |
| `QLabel` | Displays headings, labels, revenue, and database information |
| `QMessageBox` | Displays warnings, confirmations, errors, and success messages |
| `QVBoxLayout / QHBoxLayout` | Arranges the main interface vertically and groups controls horizontally |

The member table has nine columns: ID, Name, Contact, Email, Plan, Start Date, Expiry Date, Payment, and Status. The table is read-only, and selecting a row loads that member's details into the form.

### 5.3 Signals, Slots, and Event Handling
PyQt uses signals and slots to respond to user interaction. A button emits its clicked signal when pressed. The application connects that signal to a method that performs the corresponding operation.

For example, the Add Member button is connected to the `add_member()` method:
```python
    button = QPushButton(label)
    button.clicked.connect(callback)
```
The application also connects the search field's textChanged signal to refresh_table() and the table's itemSelectionChanged signal to select_member().

Other button connections include:

```python
button.clicked.connect(self.update_member)
button.clicked.connect(self.delete_member)
button.clicked.connect(self.clear_form)
```
The actual callback depends on which button is being created in build_interface().

### 5.4 Flow from User Action to Database

1. User enters member details
2. User clicks **Add Member**.
3. PyQt clicked signal calls `add_member()`.
4. `make_member_data()` prepares the record.
5. `validators.validate_member()` checks the input.
6. `storage.add_member()` executes parameterized INSERT
7. SQLite stores the record in `members.db`
8. `refresh_table()` retrieves and displays records
9. QMessageBox displays the result

***Note***: For updates and deletions, the selected table row supplies the member ID. The corresponding GUI handler calls the appropriate storage function. The GUI refreshes the table after a successful operation.

## 6. Implemented System Functions

### 6.1 gui.py

| Function/Method | Purpose |
|---|---|
| MembershipApp.build_interface() | Creates all widgets and layouts, connects signals, applies the stylesheet |
| MembershipApp.make_member_data(member_id, start_date=None) | Reads the form into a dictionary and calculates the start and expiry dates |
| MembershipApp.add_member() | Add workflow |
| MembershipApp.update_member() | 	Requires a selected member, keeps its start date, recalculates the expiry date, validates, and updates |
| MembershipApp.delete_member() | Asks for confirmation and deletes the selected member |
| MembershipApp.select_member() | Fills the form with the selected row's data |
| MembershipApp.clear_form() | Resets the form and the selection |
| MembershipApp.refresh_table() | Applies the search filter, fills the table, and updates the revenue label |
| MembershipApp.make_backup() / make_report() | Call the file functions and show the result |
| run_app() | Creates the QApplication and the window and starts the event loop |

### 6.2 storage.py

| Funcion | Parameters | Returns | Purpose |
|---|---|---|---|
| get_connection() | none | connection | Opens the SQLite database |
| initialize_ | none | none | Creates the members table if missing |
| load_members() | none | list of dictionaries | Initializes the database and returns saved members |
| get_all_members() | none | list of dictionaries | Reads all members |
| get_member() | member_id | dictionary or None | Reads one member |
| add_member() | member | ID as text | Inserts a member |
| update_member() | member_id, updated_data | True / False | Updates a member |
| delete_member() | member_id | True / False | Deletes a member |
| next_member_id() | none | ID as text | Gets the next available ID |
| total_revenue() | none | number | Adds the prices of all Paid memberships |
| membership_status() | member | "Active", "Expired", or "Unknown" | Compares the expiry date with today's date |

### 6.3 validators.py, files.py, and main.py
| Function | Purpose |
|---|---|
| validators.validate_member(data, existing_id=None) | Returns an empty string if valid, otherwise an error message. existing_id excludes the member being edited from the duplicate-email check. |
| files.log_activity(message) | Appends a timestamped line to activity_log.txt (mode "a") |
| files.create_backup() | Copies members.db to members_backup.db using SQLite's backup feature; a new backup replaces the previous one |
| files.export_report() | Writes every member, their status, and the total revenue to members_report.txt (mode "w") |
| main.main() | Loads the members (which also creates the table) and runs the app; shows a startup error dialog if an exception occurs |

## 7. Testing, Debugging, and Results

### 7.1 Test Environment

- Python version: Python 3.13.7
- PyQt version: sqllite3(3.44.4)
- Operating system: Windows 10 Version 22H2
- SQLite database: `members.db`
- Test date: November 27, 2026

### 7.2 Sample Test Matrix

The **actual result** column below shows illustrative outcomes only. Students must replace it with observations from their own test runs and include screenshots or logs.

| Test ID | Feature / Scenario | Input or precondition | Expected result | Illustrative actual result | Status* |
|---|---|---|---|---|---|
| T01 | Add valid member | 1, Jacob Lang, 09191919191, jacob@gmail.com, Basic, Unpaid | Member added. ID: 1 | `screenshots/add.png` | pass |
| T02 | Boundary: contact one digit short | Contact: 0900000001 (10 digits), other fields valid | Contact number must contain exactly 11 digits | `screenshots/contactBound.png` | pass |
| T03 | Invalid: Empty name | Name: blank | Name is required | `screenshots/name_blank.png` | pass |
| T04 | Invalid: Empty contact| Contact: blank | Contact is required | `screenshots/contact_blank` | pass |
| T05 | Invalid: Name with digits | Posh Luck1 | Name must contain alphabets only | `screenshots/nameInv.png` | pass |
| T06 | Update member data | change email: jacob@gmail.com to lang@gmail.com | member information updated | `screenshots/update.png` | pass |
| T07 | Delete a member | Delete Jacob Lang | Member record deleted | `screenshots/delete.png` | pass |
| T08 | Create backup | Click `Backup` button | saved to: backup location | `screenshots/backup.png` | pass |
| T09 | Create Report | Click `Export Report` button | saved to: report location | `screenshots/report.png` | pass |
| T10 | Update total revenue | Change ID:1 with basic membership lan from Unpaid to Paid | Total revenue from Paid memberships: PHP100 | `screenshots/paid.png` | pass |
| T11 | Search for member | Type Jacob Lang in search bar | only Jacob lang will appear on the members table | `screenshots/search.png` | pass |
| T12 | Invalid email | Email: laura | Enter a valid email address | `screenshots/emailInv.png` | pass |


### 7.3 Sample Debugging Narrative

**Issue:** In the first draft of the management system, the name was able to take other inputs other than aphabets and update was not working properly

**Investigation:** Review the code of update function and find where i can put alphabets only restriction. Found update bug which was because of email recognition where SQLite returns member_id as an integer, but the GUI passes the selected ID as text ("1"). The code compares them without converting them to the same type, so it doesn't recognize that the email belongs to the member being updated.

**Correction:** the update issue was solved by converting both member_id values to strings using str() before comparing them, ensuring the system correctly recognizes the member during an email update.
Also added the restriction for the name.

**Verification to perform:** Rerun the program and tested the issue again. results are in `screenshots/update.png` and `screenshots/nameInv.png`

## 8. Conclusion and Limitations
### 8.1 Achieved Objectives
The proposed program lets the user perform CRUD operations on pickleball members through a PyQt6 window. Records are stored in an SQLite table with constraints, input is validated before saving, expiry dates and Active/Expired status are calculated from the chosen plan, total revenue is calculated from Paid memberships, and the program can create a database backup, a text report, and an activity log.

### 8.2 Limitations
1. Member IDs can be reused. next_member_id() uses the highest existing ID plus one, so deleting the newest member lets the next new member receive the same ID.
2. The selected member is not reset when the table is refreshed. refresh_table() does not clear selected_id, so after selecting a member and then typing in the search box, the form and selected_id still refer to the earlier member, and Update or Delete would still act on that member.
3. Name rule is strict. Names with hyphens, apostrophes, or digits (for example "Mary-Ann" or "O'Brien") are rejected.
4. Only one table. Payment is stored as Paid or Unpaid, with no payment history.
Connections are not closed explicitly. The with statement commits or rolls back, but does not close the connection.
5. Some exceptions are not handled. The GUI catches only OSError, ValueError, and sqlite3.Error. An exception of another type raised inside a button handler would not be caught by the try/except in main.py, because handlers run inside the PyQt event loop.
6. Silent failure on update. If update_member() cannot find the ID, it returns False and the GUI shows no message.
7. Backup is overwritten. Each backup replaces members_backup.db.
8. No login and one user. The program assumes a single administrator on one computer.

### 8.3 Future Enhancements (not implemented)
1. Refactor into classes: Member, a MembershipPlan hierarchy, and MemberRepository
2. A payments table with a foreign key to members, and a renewal feature
3. Administrator login
4. Resetting selected_id when the table is refreshed, and using unique IDs that are never reused

## 9. References

- Python Software Foundation. *Python documentation*. https://docs.python.org/3/
- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Qt for Python / Riverbank Computing. *PyQt6 documentation and Qt widget documentation* (consult the documentation matching the installed bindings).
- SQLite. (n.d.). CREATE TABLE. https://www.sqlite.org/lang_createtable.html
W3Schools. (n.d.). *Python OOP*. https://www.w3schools.com/python/python_oop.asp

## Appendix A. Example Project Layout

```text
pickleballSys(SQLLite)/
├── _pycache_/
├── md/
├── screenshots/
├── activity_log.txt
├── main.py
├── files.py
├── gui.py
├── main.py
├── members_backup.db
├── members_report.txt
├── members.db
├── storage.py
└── validators.py
```
