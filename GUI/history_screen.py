from tkinter import *
from tkinter import ttk
from backend.audit_service import get_audit_logs

#colors and fonts

BG_DARK = "#14070B"
SIDEBAR = "#1B0A12"
SURFACE = "#22101A"
BORDER = "#3A1B28"
SELECT = "#4A1D2A"
ACCENT = "#E11D48"
TEXT = "#F7ECEE"
MUTED = "#9C8389"
FONT = "Segoe UI"


class History_screen:
    def __init__(self, parent_frame):
        self.frame = Frame(parent_frame, bg=BG_DARK)
        self.frame.pack(fill=BOTH, expand=True)
        self.setup_ui()
        self.load_logs()

    def setup_ui(self):
        body = Frame(self.frame, bg=BG_DARK)
        body.pack(fill=BOTH, expand=True, padx=40, pady=24)

        top = Frame(body, bg=BG_DARK)
        top.pack(fill=X, pady=(0, 16))

        Label(top, text="Search:", font=(FONT, 10, "bold"), fg=MUTED, bg=BG_DARK).pack(side=LEFT)
        self.ent_search = Entry(top, bg=SURFACE, fg=TEXT, relief=FLAT, insertbackground=TEXT, font=(FONT, 11))
        self.ent_search.pack(side=LEFT, padx=(10, 12), ipady=6, ipadx=10)
        self.ent_search.bind("<KeyRelease>", lambda _e: self.load_logs())

        Button(top, text="Refresh", bg=ACCENT, fg="white", font=(FONT, 10, "bold"),
               relief=FLAT, cursor="hand2", padx=14, pady=5, command=self.load_logs).pack(side=LEFT)

        border = Frame(body, bg=BORDER)
        border.pack(fill=BOTH, expand=True)
        holder = Frame(border, bg=SURFACE)
        holder.pack(fill=BOTH, expand=True, padx=1, pady=1)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=SURFACE, foreground=TEXT, fieldbackground=SURFACE,
                        rowheight=36, font=(FONT, 10), borderwidth=0)
        style.configure("Treeview.Heading", background=SIDEBAR, foreground=MUTED,
                        font=(FONT, 10, "bold"), relief=FLAT, borderwidth=0)
        style.map("Treeview", background=[("selected", SELECT)], foreground=[("selected", "white")])

        columns = ("ID", "User", "Role", "Action", "Details", "Time")
        self.tree = ttk.Treeview(holder, columns=columns, show="headings")
        widths = {"ID": 55, "User": 110, "Role": 85, "Action": 130, "Details": 320, "Time": 160}
        for col in columns:
            self.tree.heading(col, text=col, anchor=CENTER)
            self.tree.column(col, width=widths[col], anchor=CENTER)

        scroll = ttk.Scrollbar(holder, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

    def load_logs(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        keyword = self.ent_search.get().strip()
        for log in get_audit_logs(keyword):
            self.tree.insert("", END, values=(
                log["log_id"], log["username"], log["role"],
                log["action"], log["details"], log["created_at"]
            ))
