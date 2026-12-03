"""
main.py
Entry point. Loads the saved members, then starts the GUI.
Run with:  python main.py
"""
import gui
import storage


def main():
    try:
        members, skipped = storage.load_members()
    except PermissionError:
        # Do not start: saving later could overwrite a file we were not allowed to read
        gui.show_error(
            "Cannot read members.txt. Check the file permissions and try again.")
        return
    gui.run(skipped)


if __name__ == "__main__":
    main()
