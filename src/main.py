import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from src.settings import Settings
from src.icons import load_svg_icon
from src.views.dashboard import DashboardView
from src.views.chart_dashboard import ChartDashboardView
from src.views.help import HelpView
from src.views.settings import SettingsView

from src.importer import Importer
from src.const import NAME

class FinchartApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(NAME)
        self.root.geometry("1050x680")
        self.root.minsize(850, 520)

        self.settings = Settings()

        self.active_page: str | None = None
        self.icons: dict[str, tk.PhotoImage] = {}
        self.nav_buttons: dict[str, tk.Button] = {}
        self.pages: dict[str, tk.Frame] = {}

        self._build_layout()
        self._build_pages()
        self.current_page = "dashboard"
        self.show_page(self.current_page)

    def _build_layout(self):
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        # --- Top Bar ---
        self.topbar = tk.Frame(self.root, height=48, bd=1, relief="solid")
        self.topbar.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.topbar.grid_propagate(False)

        right_actions = tk.Frame(self.topbar)
        right_actions.pack(side="right", fill="y", padx=8)

        tk.Button(
            right_actions,
            text="Import XTB",
            padx=12,
            pady=4,
            command=self.import_xtb_report,
        ).pack(side="right", padx=6, pady=8)

        # --- Left Sidebar ---
        self.sidebar = tk.Frame(self.root, width=64, bd=1, relief="solid")
        self.sidebar.grid(row=1, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        top_nav = [
            ("dashboard", "finance.svg", "Dashboard"),
            ("chart_dashboard", "dashboard.svg", "Chart Dashboard"),
        ]
        for key, svg_file, label in top_nav:
            icon = load_svg_icon(svg_file, size=22, mode=self.settings.settings.mode)
            self.icons[key] = icon  # keep reference alive
            btn = tk.Button(
                self.sidebar,
                image=icon,
                relief="flat",
                cursor="hand2",
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(side="top", fill="x", pady=6, padx=6)
            self._add_tooltip(btn, label)
            self.nav_buttons[key] = btn

        bottom_nav = [
            ("settings", "settings.svg", "Settings"),
            ("help", "help.svg", "Help"),
        ]
        for key, svg_file, label in bottom_nav:
            icon = load_svg_icon(svg_file, size=22, mode=self.settings.settings.mode)
            self.icons[key] = icon
            btn = tk.Button(
                self.sidebar,
                image=icon,
                relief="flat",
                cursor="hand2",
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(side="bottom", fill="x", pady=6, padx=6)
            self._add_tooltip(btn, label)
            self.nav_buttons[key] = btn

        # --- Right Main Content Container ---
        self.content_area = tk.Frame(self.root, bg="")
        self.content_area.grid(row=1, column=1, sticky="nsew")
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)

        self.page_container = tk.Frame(self.content_area, bg="#ffffff")
        self.page_container.grid(row=0, column=0, sticky="nsew", padx=28, pady=(24, 6))
        self.page_container.grid_rowconfigure(0, weight=1)
        self.page_container.grid_columnconfigure(0, weight=1)

        footer = tk.Label(
            self.content_area,
            text="Made by Kamil Zielonka",
            bg="#ffffff",
            fg="#333333",
            font=("Arial", 9, "italic"),
        )
        footer.grid(row=1, column=0, sticky="e", padx=16, pady=(0, 8))

    def _build_pages(self):
        self.pages = {
            "dashboard": DashboardView(self.page_container),
            "chart_dashboard": ChartDashboardView(self.page_container),
            "help": HelpView(self.page_container),
            "settings": SettingsView(self.page_container, self.settings, self.rebuild),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

    def rebuild(self):
        self._build_layout()
        self._build_pages()
        self.show_page(self.current_page)

    def show_page(self, key: str):
        self.pages[key].tkraise()
        self.active_page = key

        for k, btn in self.nav_buttons.items():
            btn.config(bg="#e0e0e0" if k == key else self.sidebar.cget("bg"))

    def import_xtb_report(self):
        file_path = filedialog.askopenfilename(
            title="Import XTB Excel Report",
            filetypes=[("Excel files", "*.xlsx *.xls")],
        )
        if not file_path:
            return

        try:
            Importer.import_file(file_path)
        except Exception as e:
            messagebox.showinfo("Failure", f"{e}")
        else:
            messagebox.showinfo("Success", f"Selected:\n{file_path}")
            self.rebuild()

    @staticmethod
    def _add_tooltip(widget: tk.Widget, text: str):
        tooltip = None

        def on_enter(_event):
            nonlocal tooltip
            x = widget.winfo_rootx() + widget.winfo_width() + 6
            y = widget.winfo_rooty() + 4
            tooltip = tk.Toplevel(widget)
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{x}+{y}")
            tk.Label(
                tooltip,
                text=text,
                bg="#222222",
                fg="#ffffff",
                padx=6,
                pady=2,
                font=("Arial", 9),
            ).pack()

        def on_leave(_event):
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)


def main():
    root = tk.Tk()
    FinchartApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
