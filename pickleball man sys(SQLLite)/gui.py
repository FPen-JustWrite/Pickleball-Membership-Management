"""PyQt6 interface for the Pickleball Membership System."""
import sqlite3
from datetime import date, timedelta

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QFormLayout, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QGroupBox
)

import files
import storage
import validators


class MembershipApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pickleball Membership Management System")
        self.resize(1180, 720)
        self.setMinimumSize(980, 600)
        self.selected_id = None
        self.build_interface()
        self.refresh_table()

    def build_interface(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        heading = QLabel("Pickleball Membership Management System")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet(
            "font-size: 22px; font-weight: bold; padding: 10px;")
        main_layout.addWidget(heading)

        form_group = QGroupBox("Member Information")
        form = QFormLayout(form_group)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Letters and spaces only")
        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText("11 digits")
        self.contact_input.setMaxLength(11)
        self.email_input = QLineEdit()
        self.plan_input = QComboBox()
        self.plan_input.addItems(storage.MEMBERSHIP_TYPES)
        self.payment_input = QComboBox()
        self.payment_input.addItems(["Unpaid", "Paid"])
        form.addRow("Full Name:", self.name_input)
        form.addRow("Contact (11 digits):", self.contact_input)
        form.addRow("Email:", self.email_input)
        form.addRow("Membership Plan:", self.plan_input)
        form.addRow("Payment Status:", self.payment_input)
        main_layout.addWidget(form_group)

        button_row = QHBoxLayout()
        for label, callback in (
            ("Add Member", self.add_member),
            ("Update Selected", self.update_member),
            ("Delete Selected", self.delete_member),
            ("Clear Form", self.clear_form),
        ):
            button = QPushButton(label)
            button.clicked.connect(callback)
            button_row.addWidget(button)
        main_layout.addLayout(button_row)

        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Search by ID, name, or email:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type to search...")
        self.search_input.textChanged.connect(self.refresh_table)
        search_row.addWidget(self.search_input, 1)
        backup_button = QPushButton("Backup")
        backup_button.clicked.connect(self.make_backup)
        report_button = QPushButton("Export Report")
        report_button.clicked.connect(self.make_report)
        search_row.addWidget(backup_button)
        search_row.addWidget(report_button)
        main_layout.addLayout(search_row)

        self.table = QTableWidget(0, 9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Contact", "Email", "Plan",
            "Start Date", "Expiry Date", "Payment", "Status"
        ])
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.itemSelectionChanged.connect(self.select_member)
        main_layout.addWidget(self.table, 1)

        footer = QHBoxLayout()
        self.revenue_label = QLabel()
        self.revenue_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        footer.addWidget(self.revenue_label)
        footer.addStretch()
        footer.addWidget(QLabel("Records are stored in members.db"))
        main_layout.addLayout(footer)

        self.setStyleSheet("""
            QMainWindow { background: #f4f6f8; }
            QGroupBox { font-weight: bold; margin-top: 8px; padding: 8px; }
            QLineEdit, QComboBox, QTableWidget { background: white; padding: 5px; }
            QPushButton { padding: 7px 12px; }
        """)

    def make_member_data(self, member_id, start_date=None):
        start = start_date or date.today()
        plan = self.plan_input.currentText()
        expiry = start + timedelta(days=storage.PLANS[plan]["days"])
        return {
            "member_id": str(member_id),
            "name": self.name_input.text().strip(),
            "contact": self.contact_input.text().strip(),
            "email": self.email_input.text().strip().lower(),
            "membership_type": plan,
            "start_date": start.isoformat(),
            "expiry_date": expiry.isoformat(),
            "payment_status": self.payment_input.currentText(),
        }

    def add_member(self):
        member_id = storage.next_member_id()
        member = self.make_member_data(member_id)
        error = validators.validate_member(member)
        if error:
            QMessageBox.warning(self, "Invalid Input", error)
            return
        try:
            storage.add_member(member)
            files.log_activity(f"Added member ID {member_id}.")
            self.refresh_table()
            self.clear_form()
            QMessageBox.information(
                self, "Success", f"Member added. ID: {member_id}")
        except (OSError, ValueError, sqlite3.Error) as error:
            QMessageBox.critical(self, "Could Not Add Member", str(error))

    def update_member(self):
        if self.selected_id is None:
            QMessageBox.warning(self, "Select Member",
                                "Select a member from the table first.")
            return
        old = storage.get_member(self.selected_id)
        if old is None:
            QMessageBox.warning(self, "Not Found",
                                "The selected member could not be found.")
            self.refresh_table()
            return
        member = self.make_member_data(
            self.selected_id, date.fromisoformat(old["start_date"]))
        error = validators.validate_member(
            member, existing_id=self.selected_id)
        if error:
            QMessageBox.warning(self, "Invalid Input", error)
            return
        try:
            if storage.update_member(self.selected_id, member):
                files.log_activity(f"Updated member ID {self.selected_id}.")
                self.refresh_table()
                self.clear_form()
                QMessageBox.information(
                    self, "Success", "Member information updated.")
        except (OSError, ValueError, sqlite3.Error) as error:
            QMessageBox.critical(self, "Update Failed", str(error))

    def delete_member(self):
        if self.selected_id is None:
            QMessageBox.warning(self, "Select Member",
                                "Select a member from the table first.")
            return
        answer = QMessageBox.question(
            self, "Confirm Delete", f"Delete member ID {self.selected_id}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            member_id = self.selected_id
            if storage.delete_member(member_id):
                files.log_activity(f"Deleted member ID {member_id}.")
                self.refresh_table()
                self.clear_form()
                QMessageBox.information(
                    self, "Deleted", "Member record deleted.")
        except (OSError, sqlite3.Error) as error:
            QMessageBox.critical(self, "Delete Failed", str(error))

    def select_member(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            return
        row = selected_rows[0].row()
        self.selected_id = self.table.item(row, 0).text()
        member = storage.get_member(self.selected_id)
        if member:
            self.name_input.setText(member["name"])
            self.contact_input.setText(member["contact"])
            self.email_input.setText(member["email"])
            self.plan_input.setCurrentText(member["membership_type"])
            self.payment_input.setCurrentText(member["payment_status"])

    def clear_form(self):
        self.selected_id = None
        self.name_input.clear()
        self.contact_input.clear()
        self.email_input.clear()
        self.plan_input.setCurrentIndex(0)
        self.payment_input.setCurrentText("Unpaid")
        self.table.clearSelection()

    def refresh_table(self):
        if not hasattr(self, "table"):
            return
        query = self.search_input.text().strip().lower()
        members = storage.get_all_members()
        visible = [m for m in members if not query or query in
                   f"{m['member_id']} {m['name']} {m['email']}".lower()]
        self.table.setRowCount(len(visible))
        for row, member in enumerate(visible):
            values = [member[field] for field in storage.FIELDS]
            values.append(storage.membership_status(member))
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, column, item)
        self.revenue_label.setText(
            f"Total revenue from Paid memberships: PHP {storage.total_revenue():,.2f}"
        )

    def make_backup(self):
        try:
            path = files.create_backup()
            QMessageBox.information(
                self, "Backup Created", f"Saved to:\n{path}")
        except (OSError, sqlite3.Error) as error:
            QMessageBox.critical(self, "Backup Failed", str(error))

    def make_report(self):
        try:
            path = files.export_report()
            QMessageBox.information(
                self, "Report Exported", f"Saved to:\n{path}")
        except (OSError, sqlite3.Error) as error:
            QMessageBox.critical(self, "Export Failed", str(error))


def run_app():
    app = QApplication.instance() or QApplication([])
    window = MembershipApp()
    window.show()
    app.exec()
