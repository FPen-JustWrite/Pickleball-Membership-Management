
# CS 26 Exam 2 – Technical Documentation

## Pickleball Membership Management System

---

## A. Program Title and Overview

Pickleball Membership Management System is an application built with Python. It is designed to organize and manage membership records for a pickleball sports facility. It is intended for staff or administrators of a pickleball facility who manage player memberships.

The main purpose of the program is to provide an organized and efficient way of managing pickleball facility members. Through the system, administrators can register new players, update and view existing member information, manage membership levels, and monitor membership status. Members may also receive different benefits depending on their chosen membership level. The system uses SQLite for database management and Tkinter for its graphical user interface.

---

## B. Problem Description

Many new or small sports facilities still use manual record-keeping. This is likely to result in data inconsistency, duplication, and difficulties when updating or searching for specific members. Tracking membership expiration dates and payment records can also become time-consuming.

The system aims to solve these problems as a centralized application for managing membership data. It allows administrators to register, view, update, and delete member records.

**Inputs**

- Member's full name and contact information.
- Membership level or plan.
- Membership registration and expiration dates.
- Payment information and status.
- Join date and Expiry date

**Processing**

- Validating the information entered by the administrator.
- Determining whether each membership is Active or Expired.
- Saving and retrieving records from the SQLite database.
- Updating membership information and status.
- Processing membership payments and renewals.
- Searching and organizing member records.

**Outputs**

- Displayed member information.
- Updated membership records.
- Membership status and payment information.
- Exported membership reports and records.

---

## C. Program Objectives

1. Calculate total revenue from the quantity of paid memberships.
2. To provide CRUD operations that allow administrators to create, view, update, and delete membership records.
3. To organize members according to their membership levels and monitor their membership status.
4. To implement input validation and error handling to prevent invalid or incomplete information from being stored.
5. To provide file-handling functionality that allows administrators to export membership records and maintain backup files.

---

## D. Program Requirements and Features

**Program Requirements**

- Python
- SQLlite library
- Tkinter library

**Major Features**

- **Member Registration** – Allows administrators to enter and save new members' personal information.
- **Member Management** – Provides the ability to view, update, and delete member records.
- **Membership Management** – Allows administrators to assign membership levels and monitor membership status.
- **Payment Management** – Records membership payments and keeps track of payment information.
- **Input Validation and Error Handling** – Checks user inputs and handles errors such as empty fields, invalid values, and database problems.
- **File Handling** – Allows membership records to be manipulated in external files for backup or reporting purposes.

**Assumptions/limitations**

- Single administrator, runs locally on one computer
- No login system
- One database file

---

## E. Program Structure and Modules

```
pickleballApp/
├── main.py        # starts the app
├── gui.py         # Tkinter window, form, buttons, and member table
├── storage.py     # constants, loading/saving members.txt, CRUD on the member list
├── validators.py  # input checking
├── files.py       # backup, report export, activity log
└── members.txt    # data file (created on the first save)
```

**How the modules work together**

- `main.py` imports `gui` and `storage`. It calls `storage.load_members()` and then starts the GUI.
- `gui.py` imports `storage`, `validators`, and `files`. When the administrator clicks **Add**, it calls `validators.validate_member()` first. If the input is valid, it calls `storage.add_member()`, then refreshes the table.
- `validators.py` imports `storage` to reuse `MEMBERSHIP_TYPES` and `DELIMITER` and to check for duplicate emails.
- `files.py` imports `storage` to read the member list, `PLANS`, and the data file name for the report and backup.
- `storage.py` imports only standard-library modules.

---

## F. Data Structures

**List:** holds multiple records or choices. Used to store basic data info.

```python
MEMBERSHIP_TYPES = ["Basic", "Premium", "VIP"]
MEMBERS = ["Alice", "Jacob", "Someone"]  # In the system, the names inside will be from user input
```

**Dictionary:** maps a membership type to its details. It will be used for managing categorized data.

```python
PLANS = {
    "Basic": {"days": 30, "price": 100},
    "Premium": {"days": 90, "price": 250},
    "VIP": {"days": 365, "price": 750}
}
```

---

## G. Functions

| Function Name | Parameters | Return Value | Purpose |
|---|---|---|---|
| `add_member()` | `name, contact, email, mtype, start_date, expiry_date, pay_status` | Boolean/status | Inserts a new member into the database |
| `get_all_members()` | none | list of tuples | Fetches all members for the table |
| `update_member()` | `member_id, update details` | Boolean/status | Edit existing records. |
| `delete_member()` | `member_id` | Boolean | Remove member |
| `validate_member()` | `name, contact, email` | error message or `None` | Checks input before saving |
| `save_members()` | `add_member` | Boolean/status | Save member record |

**Excerpt 1: `save_members()`**

```python
def save_members(members):
    with open("members.txt", "w") as file:
        for member in members:
            line = (
                member["member_id"] + "|" +
                member["name"] + "|" +
                member["contact"] + "|" +
                member["email"] + "|" +
                member["membership_type"] + "|" +
                member["payment_status"]
            )
            file.write(line + "\n")
```

**Excerpt 2: `total_revenue()`**

```python
def total_revenue():
    return sum(PLANS[m["membership"]]["price"]
               for m in _members if m["pay_status"] == "Paid")
```

---

## H. File Handling

**Modes**

- `"r"` opens a file for reading only and raises an error if the file does not exist.
- `"w"` creates the file or erases and rewrites it. This is safe for `members.txt` because the program rewrites the whole current member list each time.
- `"a"` adds to the end of the file without erasing, which suits a log.

| File | Format | Mode | Purpose |
|---|---|---|---|
| `members.txt` | Plain text, one member per line, fields separated by `\|` | `"r"` to load, `"w"` to save | Main data file for all member records |

**Format of `members.txt`**

Each member is one line. The fields appear in the order given by the `FIELDS` tuple and are separated by the `|` character:

```
1|Test Player One|09000000001|test1@example.com|Premium|2026-11-16|2027-02-14|Paid
2|Test Player Two|09000000002|test2@example.com|Basic|2026-11-16|2026-12-16|Unpaid
```

---

## I. Error Handling

### Input-validation errors

These occur when the administrator enters information that does not meet the program's rules. Examples include:

- A required name or member ID is left blank.
- A member ID is already assigned to another member.
- A payment amount contains letters when a number is required.
- An invalid membership option is selected.

These can be handled using `if` statements and validation functions. For example, the program can check whether a required field is empty before adding a record.

### File and other runtime errors

| Possible error | Example | Handling |
|---|---|---|
| `FileNotFoundError` | The text file does not exist when loading begins. | Start with an empty list or create the file when saving. |
| `PermissionError` | The program cannot read or write the file because access is restricted. | Display an error message and ask the user to check file permissions. |
| `ValueError` | A value cannot be converted to the required type. | Reject the input and ask for a valid value. |

### Representative try-except example

```python
def load_members(filename):
    members = []
    try:
        with open(filename, "r") as file:
            for line in file:
                fields = line.strip().split("|")
                if len(fields) != 8:
                    print("Skipping an invalid record.")
                    continue
                member = {
                    "member_id": fields[0],
                    "name": fields[1],
                    "contact": fields[2],
                    "email": fields[3],
                    "membership_type": fields[4],
                    "start_date": fields[5],
                    "expiry_date": fields[6],
                    "payment_status": fields[7]
                }
                members.append(member)
    except FileNotFoundError:
        print("Member file not found. Starting with an empty list.")
        return []
    except PermissionError:
        print("Error: The member file cannot be accessed.")
        return []
    return members
```

**Explanation:** The function attempts to open and read the text file. If the file is missing, `FileNotFoundError` is handled and the function returns an empty list. If access is denied, `PermissionError` is handled and an error message is displayed. The function also checks that each line has the expected eight fields.

---

## J. Testing, Debugging, and Results

| Test ID | Scenario | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| T01 | Normal - Add a member | name, contact, email, mtype, pay_status | The member should be added successfully and saved in the text file. | The member was added successfully and saved in the .txt file | Pass |
| T02 | Boundary: contact number one digit short | Contact: 0900000001 (10 digits) | Rejected with "Contact number must be exactly 11 digits." Nothing saved. | The contact number must be the exact number of digits implemented successfully | Pass |
| T03 | Normal – Update member information | Change the membership type of a member | The updated information should be displayed and saved in the text file. | When clicking the update button, it does not change in the .txt file | Fail |
| T04 | Invalid – Duplicate member ID | Add a member using an ID that already exists | The system should prevent duplicate member IDs from being saved. | Still being implemented | Fail |
| T05 | Boundary – Empty member list | Open the system when there are no registered members | The system should display an empty member list without crashing. | The system runs normally | Pass |



---

## K. Conclusion

The program lets an administrator register, view, search, update, and delete pickleball members, validates input, shows each member's Active or Expired status, calculates total revenue from paid memberships, and stores all records in `members.txt` so they persist between runs.

**Limitations**

- Runs on one computer for a single administrator, with no login system
- The whole data file is rewritten on every save, which suits small amounts of data but not very large ones
- The `|` character cannot be used in names or emails
- Basic email validation only
- Payment tracking records only whether a member has paid, not a payment history

**Possible improvements**

Replace the text file with an SQLite database. Because all data handling is inside `storage.py`, `gui.py` would not need to change.

---

## L. References

GeeksforGeeks. (n.d.). *File handling in Python*. https://www.geeksforgeeks.org/python/file-handling-python/

GeeksforGeeks. (n.d.). *File modes in Python*. https://www.geeksforgeeks.org/python/file-mode-in-python/

GeeksforGeeks. (n.d.). *How to open a file using the with statement*. https://www.geeksforgeeks.org/python/how-to-open-a-file-using-the-with-statement/

W3Schools. (n.d.). *Python file handling*. https://www.w3schools.com/python/python_file_handling.asp

W3Schools. (n.d.). *Python file open*. https://www.w3schools.com/python/python_file_open.asp

W3Schools. (n.d.). *Python file write*. https://www.w3schools.com/python/python_file_write.asp
