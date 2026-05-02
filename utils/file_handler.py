import os
from tkinter import filedialog, messagebox


EXCEL_EXTENSIONS = [
    ("Excel files", "*.xls *.xlsx"),
    ("All files", "*.*"),
]


def browse_file() -> str | None:
    """Open a file dialog and return the selected file path, or None."""
    path = filedialog.askopenfilename(
        title="Select Excel file",
        filetypes=EXCEL_EXTENSIONS,
    )
    return path if path else None


def save_markdown(content: str, suggested_name: str = "output.md") -> str | None:
    """Open a save dialog and write markdown content.

    Returns the saved file path, or None if cancelled.
    """
    path = filedialog.asksaveasfilename(
        title="Save Markdown file",
        defaultextension=".md",
        filetypes=[
            ("Markdown files", "*.md"),
            ("All files", "*.*"),
        ],
        initialfile=suggested_name,
    )
    if not path:
        return None

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path
    except OSError as e:
        messagebox.showerror("Save Error", f"Could not save file:\n{e}")
        return None


def is_valid_excel(filepath: str) -> bool:
    """Check if file has a valid excel extension and exists."""
    if not os.path.isfile(filepath):
        return False
    ext = os.path.splitext(filepath)[1].lower()
    return ext in (".xls", ".xlsx")
