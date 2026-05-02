import os

import customtkinter as ctk

from converter.excel_to_md import convert_file, read_excel
from ui.markdown_frame import MarkdownFrame
from ui.preview_frame import PreviewFrame
from utils.file_handler import browse_file, save_markdown, is_valid_excel


class MainWindow(ctk.CTkFrame):
    """Main application window layout."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.pack(fill="both", expand=True)

        self._current_filepath: str | None = None
        self._convert_results: dict[str, str] = {}
        self._current_sheet: str | None = None

        # ── top toolbar ──
        self.toolbar = ctk.CTkFrame(self, height=48)
        self.toolbar.pack(fill="x", padx=10, pady=(10, 6))
        self.toolbar.pack_propagate(False)

        self.btn_browse = ctk.CTkButton(
            self.toolbar, text="Browse File",
            font=ctk.CTkFont(size=13),
            height=32,
            command=self._on_browse,
        )
        self.btn_browse.pack(side="left", padx=(0, 8))

        self.file_label = ctk.CTkLabel(
            self.toolbar, text="No file selected",
            font=ctk.CTkFont(size=12),
        )
        self.file_label.pack(side="left", fill="x", expand=True)

        self.btn_convert = ctk.CTkButton(
            self.toolbar, text="Convert",
            font=ctk.CTkFont(size=13),
            height=32,
            state="disabled",
            command=self._on_convert,
        )
        self.btn_convert.pack(side="right", padx=(8, 0))

        self.sheet_selector = ctk.CTkSegmentedButton(
            self.toolbar,
            values=[],
            command=self._on_sheet_change,
            dynamic_resizing=False,
            height=32,
        )
        self.sheet_selector.pack(side="right", padx=(0, 8))

        # ── split pane: preview | markdown ──
        self.pane = ctk.CTkFrame(self)
        self.pane.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.pane.grid_columnconfigure(0, weight=1, uniform="pane")
        self.pane.grid_columnconfigure(1, weight=1, uniform="pane")
        self.pane.grid_rowconfigure(0, weight=1)

        self.preview = PreviewFrame(self.pane, corner_radius=8,
                                    border_width=1,
                                    border_color=("gray75", "gray25"))
        self.preview.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        self.markdown = MarkdownFrame(self.pane, corner_radius=8,
                                      border_width=1,
                                      border_color=("gray75", "gray25"))
        self.markdown.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.markdown.set_on_save(self._on_save_md)
        self.markdown.set_on_copy(self._on_copy_md)

        # ── status bar ──
        self.status_bar = ctk.CTkLabel(
            self, text="Ready", anchor="w",
            font=ctk.CTkFont(size=11),
        )
        self.status_bar.pack(fill="x", padx=10, pady=(0, 6))

    # ── public API ──

    def load_file(self, filepath: str):
        """Load an Excel file (from browse or drag-drop) without converting."""
        if not is_valid_excel(filepath):
            self.status_bar.configure(text=f"Invalid file: {filepath}")
            return
        self._current_filepath = filepath
        self.file_label.configure(text=os.path.basename(filepath))
        self.status_bar.configure(text=f"Loaded: {filepath}")
        self.markdown.clear()
        self.sheet_selector.configure(values=[])
        self.btn_convert.configure(state="normal")

    # ── event handlers ──

    def _on_browse(self):
        path = browse_file()
        if path:
            self.load_file(path)

    def _on_convert(self):
        if not self._current_filepath:
            return

        if not is_valid_excel(self._current_filepath):
            self.status_bar.configure(text="Error: Invalid file")
            return

        self.status_bar.configure(text="Converting...")
        self.update_idletasks()

        try:
            self._convert_results = convert_file(self._current_filepath)
        except Exception as e:
            self.status_bar.configure(text=f"Conversion error: {e}")
            return

        # Load raw data into Excel preview panel
        try:
            raw_sheets = read_excel(self._current_filepath)
            self.preview.load_sheets(raw_sheets)
        except Exception as e:
            self.status_bar.configure(text=f"Preview error: {e}")

        sheet_names = [k for k in self._convert_results if k != "__combined__"]
        if not sheet_names:
            self.status_bar.configure(text="No sheets found")
            return

        self.sheet_selector.configure(values=sheet_names)
        first = sheet_names[0]
        self.sheet_selector.set(first)
        self._show_sheet(first)

        self.status_bar.configure(
            text=f"Converted: {len(sheet_names)} sheet(s) | "
                 f"{len(self._convert_results['__combined__'])} chars"
        )

    def _on_sheet_change(self, selected: str):
        self._show_sheet(selected)

    def _show_sheet(self, sheet_name: str):
        if sheet_name not in self._convert_results:
            return
        self.markdown.set_content(self._convert_results[sheet_name])
        self._current_sheet = sheet_name

    def _on_save_md(self, content: str):
        sheet = self._current_sheet or "output"
        name = f"{sheet}.md"
        path = save_markdown(content, suggested_name=name)
        if path:
            self.status_bar.configure(text=f"Saved: {path}")

    @staticmethod
    def _on_copy_md(content: str):
        try:
            ctk.CTkClipboard().clipboard_clear()
            ctk.CTkClipboard().append(content)
        except Exception:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(content)
            root.destroy()
