import tkinter as tk
from tkinter import ttk
import pandas as pd

from src.const import NAME
from src.database import Database


def _get_dataframe():
    with Database(NAME) as db:
        df = pd.read_sql("select * from open", db.conn)
    return df


class DashboardView(tk.Frame):
    def __init__(self, parent: tk.Widget):
        super().__init__(parent)
        self.df = _get_dataframe()
        self._sort_reverse: dict[str, bool] = {}
        self._build()

    def _build(self):
        # Colors for light / dark mode
        bg, fg, alt_bg, sel_bg, hdr_bg = (
            "#ffffff", "#111827", "#f3f4f6", "#2563eb", "#e5e7eb"
        )

        style = ttk.Style()
        style.theme_use("clam")  # Needed on Windows/macOS to style colors properly

        style.configure(
            "DF.Treeview",
            background=bg,
            foreground=fg,
            fieldbackground=bg,
            rowheight=28,
            font=("Arial", 10),
            borderwidth=0,
        )
        style.configure(
            "DF.Treeview.Heading",
            background=hdr_bg,
            foreground=fg,
            font=("Arial", 10, "bold"),
            relief="flat",
        )
        style.map(
            "DF.Treeview",
            background=[("selected", sel_bg)],
            foreground=[("selected", "#ffffff")],
        )

        # Scrollbars
        vsb = ttk.Scrollbar(self, orient="vertical")
        hsb = ttk.Scrollbar(self, orient="horizontal")

        columns = list(self.df.columns)
        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            style="DF.Treeview",
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
        )
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        # Layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Striped rows
        self.tree.tag_configure("odd", background=bg)
        self.tree.tag_configure("even", background=alt_bg)

        # Configure headings & alignment
        for col in columns:
            is_num = pd.api.types.is_numeric_dtype(self.df[col])
            anchor = "e" if is_num else "w"
            self.tree.heading(
                col,
                text=col.replace("_", " ").title(),
                anchor=anchor,
                command=lambda c=col: self._sort_by(c),
            )
            self.tree.column(col, anchor=anchor, width=120, minwidth=80)

        self._populate(self.df)

    def _populate(self, df: pd.DataFrame):
        self.tree.delete(*self.tree.get_children())

        for i, row in enumerate(df.itertuples(index=False, name=None)):
            formatted = []
            for val in row:
                if pd.isna(val):
                    formatted.append("")
                elif isinstance(val, float):
                    formatted.append(f"{val:,.2f}")
                else:
                    formatted.append(str(val))
            tag = "even" if i % 2 else "odd"
            self.tree.insert("", "end", values=formatted, tags=(tag,))

    def _sort_by(self, col: str):
        reverse = not self._sort_reverse.get(col, False)
        self._sort_reverse[col] = reverse
        sorted_df = self.df.sort_values(by=col, ascending=not reverse, na_position="last")
        self._populate(sorted_df)