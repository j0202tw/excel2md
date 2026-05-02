import os

import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD

from ui.main_window import MainWindow


class App(TkinterDnD.Tk):
    """Excel to Markdown Converter Application."""

    def __init__(self):
        TkinterDnD.Tk.__init__(self)
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")

        self.title("Excel to Markdown Converter")
        self.geometry("1000x700")
        self.minsize(800, 500)

        # center on screen
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"+{x}+{y}")

        self.main_window = MainWindow(self)

        # register drag-and-drop
        self.drop_target_register(DND_FILES)
        self.dnd_bind("<<Drop>>", self._on_drop)

    def _on_drop(self, event):
        """Handle file drop event."""
        raw = event.data
        # tkinterdnd2 may return paths wrapped in {} on Windows
        path = raw.strip("{}").strip()
        if os.path.isfile(path):
            self.main_window.load_file(path)
