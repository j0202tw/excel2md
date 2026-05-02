import customtkinter as ctk
import pandas as pd


class PreviewFrame(ctk.CTkFrame):
    """Left panel: sheet tabs + data preview table."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.sheets: dict[str, pd.DataFrame] = {}
        self._current_sheet: str | None = None
        self._sheet_buttons: list[ctk.CTkButton] = []

        # header
        self.header = ctk.CTkLabel(self, text="Excel Preview",
                                   font=ctk.CTkFont(size=14, weight="bold"))
        self.header.pack(pady=(8, 4))

        # sheet tab bar
        self.tab_frame = ctk.CTkFrame(self, height=36)
        self.tab_frame.pack(fill="x", padx=8, pady=(0, 4))
        self.tab_frame.pack_propagate(False)

        self._no_sheets_label = ctk.CTkLabel(
            self.tab_frame, text="No sheets loaded",
            font=ctk.CTkFont(size=11),
        )
        self._no_sheets_label.pack(expand=True)

        # data display: scrollable text widget (monospaced)
        self.textbox = ctk.CTkTextbox(self, wrap="none", font=ctk.CTkFont(size=12, family="Consolas"))
        self.textbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.textbox.configure(state="disabled")

    def load_sheets(self, sheets: dict[str, pd.DataFrame]):
        """Load new sheet data and render the first sheet."""
        self.sheets = sheets
        self._rebuild_tabs()
        if sheets:
            self.show_sheet(next(iter(sheets)))
        else:
            self._show_empty()

    def _rebuild_tabs(self):
        for btn in self._sheet_buttons:
            btn.destroy()
        self._sheet_buttons.clear()

        if self._no_sheets_label.winfo_exists():
            self._no_sheets_label.pack_forget()

        if not self.sheets:
            self._no_sheets_label.pack(expand=True)
            return

        for name in self.sheets:
            btn = ctk.CTkButton(
                self.tab_frame, text=name,
                command=lambda n=name: self.show_sheet(n),
                font=ctk.CTkFont(size=11),
                height=28,
                corner_radius=4,
                fg_color="transparent",
                border_width=1,
                border_color=("gray70", "gray30"),
                hover_color=("gray80", "gray25"),
            )
            btn.pack(side="left", padx=(0, 4), pady=2)
            self._sheet_buttons.append(btn)

        if self._current_sheet and self._current_sheet in self.sheets:
            self._highlight_tab(self._current_sheet)

    def _highlight_tab(self, sheet_name: str):
        for btn in self._sheet_buttons:
            if btn.cget("text") == sheet_name:
                btn.configure(fg_color=("gray60", "gray35"))
            else:
                btn.configure(fg_color="transparent")

    def show_sheet(self, sheet_name: str):
        """Display a specific sheet's data."""
        if sheet_name not in self.sheets:
            return
        self._current_sheet = sheet_name
        self._highlight_tab(sheet_name)

        df = self.sheets[sheet_name]
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")

        if df.empty:
            self.textbox.insert("1.0", "(empty sheet)")
        else:
            headers = [str(v) for v in df.iloc[0]]
            data_rows = [[str(v) if not pd.isna(v) else "" for v in row]
                         for row in df.iloc[1:].values]

            lines = []
            header_line = " | ".join(headers)
            sep_line = "-+-".join("-" * len(h) for h in headers)
            lines.append(header_line)
            lines.append(sep_line)
            for row in data_rows:
                lines.append(" | ".join(row))
            self.textbox.insert("1.0", "\n".join(lines))

        self.textbox.configure(state="disabled")

    def _show_empty(self):
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.configure(state="disabled")
