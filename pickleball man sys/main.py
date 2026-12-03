"""Starts the Pickleball Membership Management System."""
import sys
import tkinter as tk
from tkinter import messagebox

import storage
from gui import run_app


def main():
    try:
        storage.load_members()
        run_app()
    except Exception as error:
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Startup Error", str(error))
            root.destroy()
        except Exception:
            print(f"Startup Error: {error}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
