import tkinter as tk


class ChartDashboardView(tk.Frame):
    def __init__(self, parent: tk.Widget):
        super().__init__(parent, bg="#ffffff", bd=1, relief="solid")
        self._build()

    def _build(self):
        inner = tk.Frame(self, bg="#ffffff")
        inner.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(inner, text="Chart Dashboard", bg="#ffffff", font=("Arial", 24)).pack(pady=(0, 8))
        tk.Label(
            inner,
            text="Not supported yet",
            bg="#ffffff",
            fg="#555555",
            font=("Arial", 10),
        ).pack()
