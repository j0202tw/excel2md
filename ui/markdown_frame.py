import customtkinter as ctk


class MarkdownFrame(ctk.CTkFrame):
    """Right panel: markdown preview with copy/save buttons."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self._current_md: str = ""
        self._on_save_callback = None
        self._on_copy_callback = None

        # header
        self.header = ctk.CTkLabel(self, text="Markdown Output",
                                   font=ctk.CTkFont(size=14, weight="bold"))
        self.header.pack(pady=(8, 4))

        # toolbar
        self.toolbar = ctk.CTkFrame(self, height=36)
        self.toolbar.pack(fill="x", padx=8, pady=(0, 4))
        self.toolbar.pack_propagate(False)

        self.btn_save = ctk.CTkButton(
            self.toolbar, text="Save as Markdown",
            font=ctk.CTkFont(size=12),
            height=28,
            command=self._on_save,
        )
        self.btn_save.pack(side="left", padx=(0, 4), pady=2)

        self.btn_copy = ctk.CTkButton(
            self.toolbar, text="Copy to Clipboard",
            font=ctk.CTkFont(size=12),
            height=28,
            fg_color="transparent",
            border_width=1,
            border_color=("gray70", "gray30"),
            command=self._on_copy,
        )
        self.btn_copy.pack(side="left", pady=2)

        # markdown text display
        self.textbox = ctk.CTkTextbox(self, wrap="none", font=ctk.CTkFont(size=12, family="Consolas"))
        self.textbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.textbox.configure(state="disabled")

        # status label
        self.status_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=11))
        self.status_label.pack(pady=(0, 4))

    def set_content(self, md_text: str):
        """Replace the markdown preview content."""
        self._current_md = md_text
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.insert("1.0", md_text if md_text else "(no content)")
        self.textbox.configure(state="disabled")
        self.status_label.configure(text="")
        self.btn_save.configure(state="normal" if md_text else "disabled")
        self.btn_copy.configure(state="normal" if md_text else "disabled")

    def clear(self):
        """Clear the preview."""
        self.set_content("")

    def set_on_save(self, callback):
        """Set callback for save button: callback(content) -> None."""
        self._on_save_callback = callback

    def set_on_copy(self, callback):
        """Set callback for copy button: callback(content) -> None."""
        self._on_copy_callback = callback

    def _on_save(self):
        if self._on_save_callback and self._current_md:
            self._on_save_callback(self._current_md)

    def _on_copy(self):
        if self._on_copy_callback and self._current_md:
            self._on_copy_callback(self._current_md)
            self.status_label.configure(text="✓ Copied to clipboard")
