import tkinter as tk

class SettingsView(tk.Frame):
    def __init__(self, parent: tk.Widget, settings, on_save):
        super().__init__(parent, bg="#ffffff", bd=1, relief="solid")
        self.settings = settings
        self.mode_var = tk.StringVar(value=self.settings.settings.mode)
        self.on_save = on_save
        self._build()

    def _build(self):
        inner = tk.Frame(self, bg="#ffffff")
        inner.place(relx=0.5, rely=0.5, anchor="center")

        # Title
        tk.Label(
            inner,
            text="Settings",
            bg="#ffffff",
            fg="#111111",
            font=("Arial", 24, "bold"),
        ).pack(pady=(0, 4))

        tk.Label(
            inner,
            text="Not supported yet",
            bg="#ffffff",
            fg="#666666",
            font=("Arial", 10),
        ).pack(pady=(0, 24))

        # Option Row: Mode (Light / Dark)
        # row = tk.Frame(inner, bg="#ffffff")
        # row.pack(fill="x", pady=(0, 24))
        #
        # tk.Label(
        #     row,
        #     text="Theme Mode",
        #     bg="#ffffff",
        #     fg="#222222",
        #     font=("Arial", 11, "bold"),
        # ).pack(side="left", padx=(0, 24))
        #
        # rb_light = ttk.Radiobutton(
        #     row, text="Light", value="light", variable=self.mode_var
        # )
        # rb_light.pack(side="left", padx=(0, 12))
        #
        # rb_dark = ttk.Radiobutton(
        #     row, text="Dark", value="dark", variable=self.mode_var
        # )
        # rb_dark.pack(side="left")
        #
        # # Save Button
        # self.save_btn = tk.Button(
        #     inner,
        #     text="Save",
        #     command=self._save,
        #     bg="#2563eb",
        #     fg="#ffffff",
        #     activebackground="#1d4ed8",
        #     activeforeground="#ffffff",
        #     relief="flat",
        #     font=("Arial", 11, "bold"),
        #     padx=28,
        #     pady=8,
        #     cursor="hand2",
        # )
        # self.save_btn.pack(pady=(0, 8))
        #
        # # Subtle feedback label
        # self.status_label = tk.Label(
        #     inner, text="", bg="#ffffff", fg="#16a34a", font=("Arial", 9)
        # )
        # self.status_label.pack()

    # def _save(self):
    #     new_mode = self.mode_var.get()
    #     self.settings.settings.mode = new_mode
    #     self.settings.save()
    #     self.status_label.config(text=f"Saved ({new_mode} mode)")
    #     self.after(2000, lambda: self.status_label.config(text=""))
    #     self.on_save()
