from tkinter import *
from tkinter import ttk
import datetime
from database.db_manager import (
    report_stock_by_blood_type,
    report_expiring_soon,
    search_donors,
    get_blood_units,
    get_requests,
    log_action,
)

#colors

BG_DARK = "#14070B"
SIDEBAR = "#1B0A12"
SURFACE = "#22101A"
BORDER = "#3A1B28"
SELECT = "#4A1D2A"
ACCENT = "#E11D48"
TEXT = "#F7ECEE"
MUTED = "#9C8389"
SUCCESS = "#7FE0B0"
NEAR_BG, NEAR_FG = "#2E2210", "#F5C451"
EXPIRED_BG, EXPIRED_FG = "#3A1218", "#FF8095"
FONT = "Segoe UI"

UNIT_ID, UNIT_GROUP, UNIT_EXPIRY, UNIT_STATUS = 0, 1, 4, 5


class Reports_screen:
    def __init__(self, parent_frame, user_id=1, username="admin", role="Admin"):
      self.user_id = user_id
      self.username = username
      self.role = role

      self.frame = Frame(parent_frame, bg=BG_DARK)
      self.frame.pack(fill=BOTH, expand=True)

      self.setup_ui()
      self.generate_reports()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Treeview", 
                        background=SURFACE, 
                        foreground=TEXT, 
                        fieldbackground=SURFACE,
                        rowheight=38, 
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
        style.map("Dark.Vertical.TScrollbar", 
                  background=[("active", SELECT)])

    def _stat_tile(self, parent, key, caption, column):
        border = Frame(parent, bg=BORDER)
        border.grid(row=0, column=column, sticky="nsew",
                    padx=(0, 12) if column < 3 else 0)
        body = Frame(border, bg=SURFACE)
        body.pack(fill=BOTH, expand=True, padx=1, pady=1)

        value = Label(body, 
                      text="0", 
                      font=(FONT, 26, "bold"), 
                      fg=TEXT, 
                      bg=SURFACE, 
                      anchor="w")
        value.pack(fill=X, padx=20, pady=(16, 0))
        Label(body, 
              text=caption, 
              font=(FONT, 10), 
              fg=MUTED, 
              bg=SURFACE,
              anchor="w").pack(fill=X, padx=20, pady=(0, 16))
        self.stat_values[key] = value

    def _panel(self, parent, title, subtitle, column, columns, widths):
        border = Frame(parent, bg=BORDER)
        border.grid(row=0, column=column, sticky="nsew",
                    padx=(0, 12) if column == 0 else (12, 0))
        body = Frame(border, bg=SURFACE)
        body.pack(fill=BOTH, expand=True, padx=1, pady=1)

        head = Frame(body, bg=SURFACE)
        head.pack(fill=X, padx=20, pady=(18, 14))
        Label(head, 
              text=title, 
              font=(FONT, 13, "bold"), 
              fg=TEXT, 
              bg=SURFACE,
              anchor="w").pack(fill=X)
        Label(head, 
              text=subtitle, 
              font=(FONT, 10), 
              fg=MUTED, 
              bg=SURFACE,
              anchor="w").pack(fill=X, pady=(2, 0))

        holder = Frame(body, bg=SURFACE)
        holder.pack(fill=BOTH, expand=True)

        tree = ttk.Treeview(holder, columns=columns, show="headings", selectmode="browse")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=widths.get(col, 90), minwidth=60, anchor=CENTER, stretch=True)

        scroll = ttk.Scrollbar(holder, 
                               orient=VERTICAL, 
                               command=tree.yview,
                               style="Dark.Vertical.TScrollbar")
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)
        tree.pack(side=LEFT, fill=BOTH, expand=True)
        return tree, holder

    def setup_ui(self):
        self._style()
        self.stat_values = {}

        body = Frame(self.frame, bg=BG_DARK)
        body.pack(fill=BOTH, expand=True, padx=40, pady=28)

        stats = Frame(body, bg=BG_DARK)
        stats.pack(fill=X)
        stats.columnconfigure((0, 1, 2, 3), weight=1, uniform="stat")
        self._stat_tile(stats, "total", "Units on record", 0)
        self._stat_tile(stats, "available", "Available now", 1)
        self._stat_tile(stats, "issued", "Issued to hospitals", 2)
        self._stat_tile(stats, "attention", "Need attention", 3)

        panels = Frame(body, bg=BG_DARK)
        panels.pack(fill=BOTH, expand=True, pady=(24, 0))
        panels.columnconfigure((0, 1), weight=1, uniform="panel")
        panels.rowconfigure(0, weight=1)

        self.tree1, _ = self._panel(
            panels, "Stock by blood group", "Units on record for each group", 0,
            ("Blood Group", "Available", "Issued", "Expired", "Total"),
            {"Blood Group": 100})
        self.tree1.tag_configure("ok", background=SURFACE, foreground=TEXT)
        self.tree1.tag_configure("empty", background=SURFACE, foreground=EXPIRED_FG)
        self.tree1.tag_configure("total", background=SIDEBAR, foreground=TEXT,
                                 font=(FONT, 11, "bold"))

        self.tree2, self.holder2 = self._panel(
            panels, "Needs attention", "Available units that expire within 7 days or are past expiry", 1,
            ("Unit ID", "Blood Group", "Expiry Date", "Status"),
            {"Expiry Date": 120, "Status": 120})
        self.tree2.tag_configure("near", background=NEAR_BG, foreground=NEAR_FG)
        self.tree2.tag_configure("expired", background=EXPIRED_BG, foreground=EXPIRED_FG)

        self.empty_lbl = Label(self.holder2, 
                               text="Nothing needs attention.\nAll available units are in date.",
                               font=(FONT, 12), 
                               fg=MUTED, 
                               bg=SURFACE, 
                               justify=CENTER)

    def generate_reports(self):
        for tree in (self.tree1, self.tree2):
            for row in tree.get_children():
                tree.delete(row)

        all_units = get_blood_units(status="All")
        today = datetime.date.today()
        blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        stock_summary = {g: {"Available": 0, "Issued": 0, "Expired": 0, "Total": 0}
                         for g in blood_groups}

        for unit in all_units:
            group = unit["blood_type"]
            status = unit["status"]
            if group in stock_summary:
                if status in stock_summary[group]:
                    stock_summary[group][status] += 1
                stock_summary[group]["Total"] += 1

        totals = {"Available": 0, "Issued": 0, "Expired": 0, "Total": 0}
        for group in blood_groups:
            data = stock_summary[group]
            for key in totals:
                totals[key] += data[key]
            tag = "empty" if data["Available"] == 0 else "ok"
            self.tree1.insert("", END, values=(group, data["Available"], data["Issued"],
                                               data["Expired"], data["Total"]), tags=(tag,))
        self.tree1.insert("", END, values=("All", totals["Available"], totals["Issued"],
                                           totals["Expired"], totals["Total"]), tags=("total",))

        attention = 0
        for unit in all_units:
            if unit["status"] != "Available":
                continue
            try:
                expiry = datetime.datetime.strptime(unit["expiry_date"], "%Y-%m-%d").date()
            except (ValueError, TypeError):
                continue
            days_left = (expiry - today).days

            if days_left < 0:
                label, tag = "Expired", "expired"
            elif days_left <= 7:
                label, tag = "Expiring soon", "near"
            else:
                continue

            attention += 1
            self.tree2.insert("", END, values=(unit["unit_id"], unit["blood_type"],
                                               unit["expiry_date"], label), tags=(tag,))

        self.stat_values["total"].config(text=str(totals["Total"]))
        self.stat_values["available"].config(text=str(totals["Available"]), fg=SUCCESS)
        self.stat_values["issued"].config(text=str(totals["Issued"]))
        self.stat_values["attention"].config(text=str(attention),
                                             fg=NEAR_FG if attention else TEXT)

        if attention == 0:
            self.empty_lbl.place(relx=0.5, rely=0.4, anchor=CENTER)
        else:
            self.empty_lbl.place_forget()