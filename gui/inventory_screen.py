from tkinter import *
from tkinter import ttk
import datetime
from backend.inventory_service import get_blood_units

#colors and fonts

BG_DARK = "#14070B"
SIDEBAR = "#1B0A12"
SURFACE = "#22101A"
FIELD = "#22101A"
BORDER = "#3A1B28"
SELECT = "#4A1D2A"
ACCENT = "#E11D48"
TEXT = "#F7ECEE"
MUTED = "#9C8389"
FONT = "Segoe UI"

OK_FG = "#7FE0B0"
NEAR_BG, NEAR_FG, NEAR_DOT = "#2E2210", "#F5C451", "#F5C451"
EXPIRED_BG, EXPIRED_FG, EXPIRED_DOT = "#3A1218", "#FF8095", "#FF5A73"


class Inventory_screen:
    def __init__(self, parent_frame):
        self.frame = Frame(parent_frame, bg=BG_DARK)
        self.frame.pack(fill=BOTH, expand=True)

        self.setup_ui()
        self.update_table(get_blood_units(status="All"))

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")

        self.frame.option_add("*TCombobox*Listbox.background", FIELD)
        self.frame.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.frame.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.frame.option_add("*TCombobox*Listbox.selectForeground", "white")
        self.frame.option_add("*TCombobox*Listbox.font", (FONT, 11))

        style.configure("TCombobox",
                        fieldbackground=FIELD,
                        background=FIELD,
                        foreground=TEXT,
                        arrowcolor=MUTED,
                        bordercolor=BORDER,
                        lightcolor=BORDER,
                        darkcolor=BORDER,
                        padding=6)
        style.map("TCombobox",
                  fieldbackground=[("readonly", FIELD)],
                  foreground=[("readonly", TEXT)],
                  selectbackground=[("readonly", FIELD)],
                  selectforeground=[("readonly", TEXT)],
                  bordercolor=[("focus", ACCENT)],
                  arrowcolor=[("active", TEXT)])

        style.configure("Treeview",
                        background=SURFACE,
                        foreground=TEXT,
                        fieldbackground=SURFACE,
                        rowheight=40,
                        font=(FONT, 11),
                        borderwidth=0,
                        relief=FLAT)
        style.map("Treeview",
                  background=[("selected", SELECT)],
                  foreground=[("selected", "white")])

        style.configure("Treeview.Heading",
                        background=SIDEBAR,
                        foreground=MUTED,
                        font=(FONT, 10, "bold"),
                        relief=FLAT,
                        borderwidth=0,
                        padding=(8, 10))

        style.map("Treeview.Heading", background=[("active", SIDEBAR)])
        style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

        style.configure("Dark.Vertical.TScrollbar",
                        background=BORDER,
                        troughcolor=SURFACE,
                        bordercolor=SURFACE,
                        lightcolor=BORDER,
                        darkcolor=BORDER,
                        arrowcolor=MUTED,
                        gripcount=0,
                        relief=FLAT)

        style.map("Dark.Vertical.TScrollbar", background=[("active", SELECT)])

    def _filter_box(self, parent, label, values):
        box = Frame(parent, bg=BG_DARK)
        box.pack(side=LEFT, padx=(0, 20))
        Label(box,
              text=label,
              font=(FONT, 10, "bold"),
              fg=MUTED,
              bg=BG_DARK,
              anchor="w").pack(fill=X, pady=(0, 6))
        combo = ttk.Combobox(box,
                             values=values,
                             state="readonly",
                             font=(FONT, 11),
                             width=14)
        combo.set("All")
        combo.pack()
        combo.bind("<<ComboboxSelected>>", self.filter_table)
        return combo

    def _legend_item(self, parent, color, text):
        item = Frame(parent, bg=BG_DARK)
        item.pack(side=LEFT, padx=(16, 0))

        dot = Canvas(item,
                     width=10,
                     height=10,
                     bg=BG_DARK,
                     highlightthickness=0)

        dot.pack(side=LEFT, padx=(0, 6))
        dot.create_oval(1, 1, 9, 9, fill=color, outline=color)
        Label(item,
              text=text,
              font=(FONT, 10),
              fg=MUTED,
              bg=BG_DARK).pack(side=LEFT)

    def setup_ui(self):
        self._style()

        body = Frame(self.frame, bg=BG_DARK)
        body.pack(fill=BOTH, expand=True, padx=40, pady=28)

        toolbar = Frame(body, bg=BG_DARK)
        toolbar.pack(fill=X)

        self.blood_groups = ["All", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        self.status_options = ["All", "Available", "Issued", "Expired"]
        self.combo_filter = self._filter_box(toolbar, "Blood group", self.blood_groups)
        self.combo_status = self._filter_box(toolbar, "Status", self.status_options)

        info = Frame(toolbar, bg=BG_DARK)
        info.pack(side=RIGHT, anchor="s")
        self.count_lbl = Label(info,
                               text="",
                               font=(FONT, 11, "bold"),
                               fg=TEXT,
                               bg=BG_DARK)
        self.count_lbl.pack(side=RIGHT)

        legend = Frame(toolbar, bg=BG_DARK)
        legend.pack(side=RIGHT, anchor="s", padx=(0, 28))
        self._legend_item(legend, OK_FG, "Fresh")
        self._legend_item(legend, NEAR_DOT, "Expires within 7 days")
        self._legend_item(legend, EXPIRED_DOT, "Expired")

        border = Frame(body, bg=BORDER)
        border.pack(fill=BOTH, expand=True, pady=(22, 0))
        holder = Frame(border, bg=SURFACE)
        holder.pack(fill=BOTH, expand=True, padx=1, pady=1)

        columns = ("Unit ID", "Blood Group", "Component", "Donation Date", "Expiry Date", "Status")
        self.tree = ttk.Treeview(holder, columns=columns, show="headings", selectmode="browse")

        widths = {"Unit ID": 90, "Blood Group": 110, "Component": 120,
                  "Donation Date": 150, "Expiry Date": 150, "Status": 120}
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col,
                             width=widths[col],
                             minwidth=80,
                             anchor=CENTER,
                             stretch=True)

        self.tree.tag_configure("ok", background=SURFACE, foreground=TEXT)
        self.tree.tag_configure("issued", background=SURFACE, foreground=MUTED)
        self.tree.tag_configure("near", background=NEAR_BG, foreground=NEAR_FG)
        self.tree.tag_configure("expired", background=EXPIRED_BG, foreground=EXPIRED_FG)

        scroll = ttk.Scrollbar(holder, orient=VERTICAL, command=self.tree.yview,
                               style="Dark.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        self.empty_lbl = Label(holder, text="No units match these filters.",
                               font=(FONT, 12), fg=MUTED, bg=SURFACE)

    def _row_tag(self, unit, today):
        status = unit[5]
        if status == "Expired":
            return "expired"
        if status == "Issued":
            return "issued"
        if status == "Available":
            try:
                expiry = datetime.datetime.strptime(unit[4], "%Y-%m-%d").date()
            except (ValueError, TypeError):
                return "ok"
            days_left = (expiry - today).days
            if days_left < 0:
                return "expired"
            if days_left <= 7:
                return "near"
        return "ok"

    def update_table(self, data_to_display):
        for row in self.tree.get_children():
            self.tree.delete(row)

        today = datetime.date.today()
        for unit in data_to_display:
            row_values = (
                unit["unit_id"],
                unit["blood_type"],
                unit["component"],
                unit["collected_date"],
                unit["expiry_date"],
                unit["status"],
            )
            self.tree.insert("", END, values=row_values, tags=(self._row_tag(row_values, today),))

        total = len(get_blood_units(status="All"))
        shown = len(data_to_display)
        self.count_lbl.config(text=f"{shown} of {total} units")

        if shown == 0:
            self.empty_lbl.place(relx=0.5, rely=0.4, anchor=CENTER)
        else:
            self.empty_lbl.place_forget()

    def filter_table(self, event=None):
        selected_group = self.combo_filter.get() or "All"
        selected_status = self.combo_status.get() or "All"

        filtered_results = get_blood_units(selected_group, selected_status)
        self.update_table(filtered_results)
