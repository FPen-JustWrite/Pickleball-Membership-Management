"""
gui.py
Tkinter interface. It contains no file-reading or data rules: it collects the
input, calls validators / storage / files, and shows the results.
"""
import tkinter as tk
from tkinter import messagebox, ttk

import files
import storage
from validators import validate_member

# Order of the form values (same order as the parameters of validate_member / add_member)
FORM_KEYS = ("member_id", "name", "contact", "email",
             "membership_type", "payment_status")

# (column title, width in pixels)
COLUMNS = (("ID", 70), ("Name", 160), ("Contact", 110), ("Email", 190),
           ("Membership", 90), ("Start", 90), ("Expiry", 90),
           ("Payment", 70), ("Status", 70))

SAVE_FAILED_MESSAGE = "Could not save to members.txt. Check that the file is not read-only."


class MemberApp:
    def __init__(self, root):
        self.root = root
        root.title("Pickleball Membership Management System")
        root.geometry("1060x640")
        root.minsize(900, 560)

        self.vars = {key: tk.StringVar() for key in FORM_KEYS}
        self.search_var = tk.StringVar()
        self.summary_var = tk.StringVar()

        self.build_form()
        self.build_buttons()
        self.build_table()
        self.build_summary()
        self.clear_form()
        self.refresh_table()

    # ------------------------------------------------------------ building the window

    def build_form(self):
        frame = ttk.LabelFrame(self.root, text="Member details", padding=10)
        frame.pack(fill="x", padx=10, pady=(10, 5))

        fields = (
            ("Member ID", "member_id", None),
            ("Name", "name", None),
            ("Contact (11 digits)", "contact", None),
            ("Email", "email", None),
            ("Membership", "membership_type", storage.MEMBERSHIP_TYPES),
            ("Payment", "payment_status", storage.PAYMENT_STATUSES),
        )
        for index, (label, key, choices) in enumerate(fields):
            row, col = divmod(index, 2)
            ttk.Label(frame, text=label).grid(
                row=row, column=col * 2, sticky="w", padx=(0, 8), pady=4)
            if choices is None:
                widget = ttk.Entry(
                    frame, textvariable=self.vars[key], width=34)
            else:
                widget = ttk.Combobox(frame, textvariable=self.vars[key],
                                      values=choices, state="readonly", width=31)
            widget.grid(row=row, column=col * 2 + 1,
                        sticky="w", padx=(0, 24), pady=4)

    def build_buttons(self):
        bar = ttk.Frame(self.root)
        bar.pack(fill="x", padx=10, pady=5)
        ttk.Button(bar, text="Add", command=self.add_clicked).pack(
            side="left", padx=(0, 5))
        ttk.Button(bar, text="Update", command=self.update_clicked).pack(
            side="left", padx=5)
        ttk.Button(bar, text="Delete", command=self.delete_clicked).pack(
            side="left", padx=5)
        ttk.Button(bar, text="Clear", command=self.clear_form).pack(
            side="left", padx=5)
        ttk.Button(bar, text="Export Report",
                   command=self.report_clicked).pack(side="right")
        ttk.Button(bar, text="Backup Data", command=self.backup_clicked).pack(
            side="right", padx=5)

        search = ttk.Frame(self.root)
        search.pack(fill="x", padx=10, pady=5)
        ttk.Label(search, text="Search (name or ID):").pack(side="left")
        entry = ttk.Entry(search, textvariable=self.search_var, width=30)
        entry.pack(side="left", padx=5)
        entry.bind("<Return>", lambda event: self.search_clicked())
        ttk.Button(search, text="Search", command=self.search_clicked).pack(
            side="left", padx=5)
        ttk.Button(search, text="Show All",
                   command=self.show_all_clicked).pack(side="left")

    def build_table(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        names = [name for name, width in COLUMNS]
        self.tree = ttk.Treeview(frame, columns=names,
                                 show="headings", selectmode="browse")
        for name, width in COLUMNS:
            self.tree.heading(name, text=name)
            self.tree.column(name, width=width, anchor="w")
        scrollbar = ttk.Scrollbar(
            frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("expired", foreground="red")
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def build_summary(self):
        ttk.Label(self.root, textvariable=self.summary_var).pack(
            fill="x", padx=10, pady=(0, 10), anchor="w")

    # -------------------------------------------------------------- helper methods

    def read_form(self):
        """Return the form values as a tuple, in FORM_KEYS order, with spaces trimmed."""
        return tuple(self.vars[key].get().strip() for key in FORM_KEYS)

    def clear_form(self):
        for key in FORM_KEYS:
            self.vars[key].set("")
        self.vars["payment_status"].set("Unpaid")
        self.tree.selection_remove(self.tree.selection())

    def refresh_table(self, members=None):
        """Show all members, or only the list given (used by search)."""
        all_members = storage.get_all_members()
        shown = all_members if members is None else members

        self.tree.delete(*self.tree.get_children())
        for m in shown:
            status = storage.get_status(m)
            row = (m["member_id"], m["name"], m["contact"], m["email"],
                   m["membership_type"], m["start_date"], m["expiry_date"],
                   m["payment_status"], status)
            tags = ("expired",) if status == "Expired" else ()
            # The member ID is used as the row id, so we can find the member again on click
            self.tree.insert(
                "", "end", iid=m["member_id"], values=row, tags=tags)

        self.summary_var.set(
            f"Showing {len(shown)} of {len(all_members)} members    |    "
            f"Total revenue (Paid members): {storage.total_revenue()}")

    def unexpected_error(self, action, error):
        """Safety net for bugs: log the error and show a general message."""
        files.log_action(f"Unexpected error while {action}: {error!r}")
        messagebox.showerror("Unexpected error",
                             "Something went wrong. See activity.log for details.")

    # ---------------------------------------------------------------- button actions

    def on_row_select(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
        member = storage.find_member(selected[0])
        if member is None:
            return
        for key in FORM_KEYS:
            self.vars[key].set(member[key])

    def add_clicked(self):
        values = self.read_form()
        error = validate_member(*values)
        if error:
            messagebox.showerror("Invalid input", error)
            return
        try:
            if storage.add_member(*values):
                files.log_action(f"Added member {values[0]}: {values[1]}")
                self.clear_form()
                self.refresh_table()
                messagebox.showinfo("Success", "Member added.")
            else:
                messagebox.showerror("Save failed", SAVE_FAILED_MESSAGE)
        except Exception as error:
            self.unexpected_error("adding a member", error)

    def update_clicked(self):
        values = self.read_form()
        error = validate_member(*values, is_update=True)
        if error:
            messagebox.showerror("Invalid input", error)
            return
        try:
            if storage.update_member(*values):
                files.log_action(f"Updated member {values[0]}")
                self.refresh_table()
                messagebox.showinfo("Success", "Member updated.")
            else:
                messagebox.showerror("Save failed", SAVE_FAILED_MESSAGE)
        except Exception as error:
            self.unexpected_error("updating a member", error)

    def delete_clicked(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "No selection", "Select a member in the table first.")
            return
        member_id = selected[0]
        if not messagebox.askyesno("Confirm delete", f"Delete member {member_id}?"):
            return
        try:
            if storage.delete_member(member_id):
                files.log_action(f"Deleted member {member_id}")
                self.clear_form()
                self.refresh_table()
            else:
                messagebox.showerror("Delete failed", SAVE_FAILED_MESSAGE)
        except Exception as error:
            self.unexpected_error("deleting a member", error)

    def search_clicked(self):
        keyword = self.search_var.get().strip()
        try:
            if keyword == "":
                self.refresh_table()
            else:
                self.refresh_table(storage.search_members(keyword))
        except Exception as error:
            self.unexpected_error("searching", error)

    def show_all_clicked(self):
        self.search_var.set("")
        self.refresh_table()

    def backup_clicked(self):
        try:
            backup_name = files.backup_data()
            if backup_name is None:
                messagebox.showerror("Backup failed",
                                     "Could not create a backup. Has any member been saved yet?")
            else:
                files.log_action(f"Created backup {backup_name}")
                messagebox.showinfo(
                    "Backup created", f"Saved as {backup_name}")
        except Exception as error:
            self.unexpected_error("creating a backup", error)

    def report_clicked(self):
        try:
            if files.export_report():
                files.log_action("Exported membership report")
                messagebox.showinfo("Report exported",
                                    f"Saved as {files.REPORT_FILENAME}")
            else:
                messagebox.showerror(
                    "Export failed", "Could not write the report file.")
        except Exception as error:
            self.unexpected_error("exporting the report", error)


# ------------------------------------------------------------ functions for main.py

def show_error(message):
    """Show an error dialog before the main window exists."""
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Error", message)
    root.destroy()


def run(skipped_lines=0):
    """Create the main window and start the program."""
    root = tk.Tk()
    MemberApp(root)
    if skipped_lines > 0:
        root.after(200, lambda: messagebox.showwarning(
            "Data file warning",
            f"{skipped_lines} invalid line(s) in members.txt were skipped."))
    root.mainloop()
