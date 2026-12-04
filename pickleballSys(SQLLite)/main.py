"""Starts the Pickleball Membership Management System."""
import sys
from PyQt6.QtWidgets import QApplication, QMessageBox

import storage
from gui import run_app


def main():
    try:
        storage.load_members()
        run_app()
    except Exception as error:
        app = QApplication.instance() or QApplication(sys.argv)
        QMessageBox.critical(None, "Startup Error", str(error))
        sys.exit(1)


if __name__ == "__main__":
    main()
