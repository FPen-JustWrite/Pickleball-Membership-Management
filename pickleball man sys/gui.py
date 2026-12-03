"""Tkinter interface for the Pickleball Membership System."""
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

import files
import storage
import validators


class MembershipApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pickleball Membership Management System")
        self.root.geometry("1120x680")
        self.root.minsize(950, 580)
        self.selected_id = None

        self.name_var = tk.StringVar()
        self.contact_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.plan_var = tk.StringVar(value=storage.MEMBERSHIP_TYPES[0])
        self.payment_var = tk.StringVar(value="Unpaid")
        self.search_var = tk.StringVar()
        self.revenue_var = tk.StringVar()

        self.build_interface()
        self.refresh_table()

    def build_interface(self):
        ttk.Label(
            self.root, text="Pickleball Membership Management System",
            font=("Arial", 18, "bold")
        ).pack(pady=(14, 8))

        form = ttk.LabelFrame(self.root, text="Member Information", padding=12)
        form.pack(fill="x", padx=14, pady=8)

        for col, (label, variable) in enumerate((
            ("Full Name", self.name_var),
            ("Contact (11 digits)", self.contact_var),
            ("Email", self.email_var),
        )):
            ttk.Label(form, text=label).grid(
                row=0, column=col, sticky="w", padx=6)
            ttk.Entry(form, textvariable=variable, width=30).grid(
                row=1, column=col, sticky="ew", padx=6, pady=4
            )

        ttk.Label(form, text="Membership Plan").grid(
            row=2, column=0, sticky="w", padx=6, pady=(10, 2))
        ttk.Combobox(
            form, textvariable=self.plan_var, values=storage.MEMBERSHIP_TYPES,
            state="readonly"
        ).grid(row=3, column=0, sticky="ew", padx=6)

        ttk.Label(form, text="Payment Status").grid(
            row=2, column=1, sticky="w", padx=6, pady=(10, 2))
        ttk.Combobox(
            form, textvariable=self.payment_var, values=("Paid", "Unpaid"),
            state="readonly"
        ).grid(row=3, column=1, sticky="ew", padx=6)

        for col in range(3):
            form.columnconfigure(col, weight=1)

        buttons = ttk.Frame(form)
        buttons.grid(row=4, column=0, columnspan=3,
                     sticky="w", padx=6, pady=12)
        ttk.Button(buttons, text="Add Member", command=self.add_member).pack(
            side="left", padx=(0, 6))
        ttk.Button(buttons, text="Update Selected",
                   command=self.update_member).pack(side="left", padx=6)
        ttk.Button(buttons, text="Delete Selected",
                   command=self.delete_member).pack(side="left", padx=6)
        ttk.Button(buttons, text="Clear Form",
                   command=self.clear_form).pack(side="left", padx=6)

        tools = ttk.Frame(self.root)
        tools.pack(fill="x", padx=14, pady=5)
        ttk.Label(tools, text="Search by ID, name, or email:").pack(side="left")
        ttk.Entry(tools, textvariable=self.search_var,
                  width=32).pack(side="left", padx=7)
        self.search_var.trace_add("write", lambda *_: self.refresh_table())
        ttk.Button(tools, text="Backup", command=self.make_backup).pack(
            side="right", padx=4)
        ttk.Button(tools, text="Export Report",
                   command=self.make_report).pack(side="right", padx=4)

        columns = (
            "member_id", "name", "contact", "email", "membership_type",
            "start_date", "expiry_date", "payment_status", "status"
        )
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=14, pady=6)
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        titles = ("ID", "Name", "Contact", "Email", "Plan", "Start Date",
                  "Expiry Date", "Payment", "Status")
        widths = (45, 145, 105, 180, 85, 90, 90, 75, 75)
        for column, title, width in zip(columns, titles, widths):
            self.tree.heading(column, text=title)
            self.tree.column(column, width=width, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind("<<TreeviewSelect>>", self.select_member)

        footer = ttk.Frame(self.root)
        footer.pack(fill="x", padx=14, pady=(2, 12))
        ttk.Label(footer, textvariable=self.revenue_var,
                  font=("Arial", 11, "bold")).pack(side="left")
        ttk.Label(footer, text="Records are stored in members.txt").pack(
            side="right")

    def make_member_data(self, member_id, start_date=None):
        start = start_date or date.today()
        plan = self.plan_var.get()
        expiry = start + timedelta(days=storage.PLANS[plan]["days"])
        return {
            "member_id": str(member_id),
            "name": self.name_var.get().strip(),
            "contact": self.contact_var.get().strip(),
            "email": self.email_var.get().strip().lower(),
            "membership_type": plan,
            "start_date": start.isoformat(),
            "expiry_date": expiry.isoformat(),
            "payment_status": self.payment_var.get(),
        }

    def add_member(self):
        member_id = storage.next_member_id()
        member = self.make_member_data(member_id)
        error = validators.validate_member(member)
        if error:
            messagebox.showerror("Invalid Input", error)
            return
        try:
            storage.add_member(member)
            files.log_activity(f"Added member ID {member_id}.")
            self.refresh_table()
            self.clear_form()
            messagebox.showinfo("Success", f"Member added. ID: {member_id}")
        except (OSError, ValueError) as error:
            messagebox.showerror("Could Not Add Member", str(error))

    def update_member(self):
        if not self.selected_id:
            messagebox.showwarning(
                "Select Member", "Select a member from the table first.")
            return
        old = storage.get_member(self.selected_id)
        if old is None:
            messagebox.showerror(
                "Not Found", "The selected member could not be found.")
            self.refresh_table()
            return

        member = self.make_member_data(
            self.selected_id, date.fromisoformat(old["start_date"])
        )
        error = validators.validate_member(
            member, existing_id=self.selected_id)
        if error:
            messagebox.showerror("Invalid Input", error)
            return
        try:
            if storage.update_member(self.selected_id, member):
                files.log_activity(f"Updated member ID {self.selected_id}.")
                self.refresh_table()
                self.clear_form()
                messagebox.showinfo("Success", "Member information updated.")
        except OSError as error:
            messagebox.showerror("Update Failed", str(error))

    def delete_member(self):
        if not self.selected_id:
            messagebox.showwarning(
                "Select Member", "Select a member from the table first.")
            return
        if not messagebox.askyesno("Confirm Delete", f"Delete member ID {self.selected_id}?"):
            return
        try:
            member_id = self.selected_id
            if storage.delete_member(member_id):
                files.log_activity(f"Deleted member ID {member_id}.")
                self.refresh_table()
                self.clear_form()
                messagebox.showinfo("Deleted", "Member record deleted.")
        except OSError as error:
            messagebox.showerror("Delete Failed", str(error))

    def select_member(self, _event=None):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_id = str(values[0])
        member = storage.get_member(self.selected_id)
        if member:
            self.name_var.set(member["name"])
            self.contact_var.set(member["contact"])
            self.email_var.set(member["email"])
            self.plan_var.set(member["membership_type"])
            self.payment_var.set(member["payment_status"])

    def clear_form(self):
        self.selected_id = None
        self.name_var.set("")
        self.contact_var.set("")
        self.email_var.set("")
        self.plan_var.set(storage.MEMBERSHIP_TYPES[0])
        self.payment_var.set("Unpaid")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def refresh_table(self):
        if not hasattr(self, "tree"):
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        query = self.search_var.get().strip().lower()
        for member in storage.get_all_members():
            text = f"{member['member_id']} {member['name']} {member['email']}".lower(
            )
            if query and query not in text:
                continue
            values = [member[field] for field in storage.FIELDS]
            values.append(storage.membership_status(member))
            self.tree.insert("", "end", values=values)
        self.revenue_var.set(
            f"Total revenue from Paid memberships: PHP {storage.total_revenue():,.2f}"
        )

    def make_backup(self):
        try:
            path = files.create_backup()
            messagebox.showinfo("Backup Created", f"Saved to:\\n{path}")
        except OSError as error:
            messagebox.showerror("Backup Failed", str(error))

    def make_report(self):
        try:
            path = files.export_report()
            messagebox.showinfo("Report Exported", f"Saved to:\\n{path}")
        except OSError as error:
            messagebox.showerror("Export Failed", str(error))


def run_app():
    root = tk.Tk()
    MembershipApp(root)
    root.mainloop()
