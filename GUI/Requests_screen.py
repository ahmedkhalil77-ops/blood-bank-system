from tkinter import *
from tkinter import ttk
import datetime
from database.db_manager import (
    get_hospitals,
    create_request,
    allocate_unit_to_request,
    log_action,
)
from core.cpp_bridge import find_best_compatible_unit


#colors
BG_DARK = "#14070B"
SIDEBAR = "#1B0A12"
SURFACE = "#22101A"
FIELD = "#22101A"
BORDER = "#3A1B28"
SELECT = "#4A1D2A"
ACCENT = "#E11D48"
ACCENT_HOVER = "#F43F5E"
TEXT = "#F7ECEE"
MUTED = "#9C8389"
SUCCESS = "#3DDC97"
ERROR = "#FF8095"
NEAR_BG, NEAR_FG = "#2E2210", "#F5C451"
FONT = "Segoe UI"

UNIT_ID, UNIT_GROUP, UNIT_EXPIRY, UNIT_STATUS = 0, 1, 4, 5

###
class Requests_screen:
    def __init__(self, parent_frame, user_id=1, username="admin", role="Admin"):
        self.user_id = user_id
        self.username = username
        self.role = role

        self.frame = Frame(parent_frame, bg=BG_DARK)
        self.frame.pack(fill=BOTH, expand=True)

        self.compatibility = {
            "A+": ["A+", "A-", "O+", "O-"],
            "A-": ["A-", "O-"],
            "B+": ["B+", "B-", "O+", "O-"],
            "B-": ["B-", "O-"],
            "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
            "AB-": ["A-", "B-", "AB-", "O-"],
            "O+": ["O+", "O-"],
            "O-": ["O-"]
        }
        self.blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        self.quantity = 1

        self.setup_ui()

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
                        padding=8)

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
        style.map("Dark.Vertical.TScrollbar", 
                  background=[("active", SELECT)])

    def _caption(self, parent, text, column):
        Label(parent, 
              text=text, 
              font=(FONT, 10, "bold"), 
              fg=MUTED, 
              bg=SURFACE,
              anchor="w").grid(row=0, column=column, sticky="w", pady=(0, 6))

    def _entry_box(self, parent):
        border = Frame(parent, bg=BORDER)
        inner = Frame(border, bg=FIELD)
        inner.pack(fill=BOTH, expand=True, padx=1, pady=1)
        entry = Entry(inner, 
                      font=(FONT, 11), 
                      bg=FIELD, 
                      fg=TEXT, 
                      relief=FLAT, 
                      bd=0,
                      highlightthickness=0, 
                      insertbackground=TEXT)
        entry.pack(fill=BOTH, expand=True, padx=12, ipady=9)
        entry.bind("<FocusIn>", lambda _e: border.config(bg=ACCENT))
        entry.bind("<FocusOut>", lambda _e: border.config(bg=BORDER))
        return border, entry

    def _stepper(self, parent):
        border = Frame(parent, bg=BORDER)
        inner = Frame(border, bg=FIELD)
        inner.pack(fill=BOTH, expand=True, padx=1, pady=1)
        inner.columnconfigure(1, weight=1)

        def make_button(text, delta, column):
            btn = Label(inner, 
                        text=text, 
                        font=(FONT, 13, "bold"), 
                        fg=MUTED, 
                        bg=FIELD,
                        cursor="hand2", 
                        width=3)
            btn.grid(row=0, column=column, sticky="nsew")
            btn.bind("<Button-1>", lambda _e: self._change_quantity(delta))
            btn.bind("<Enter>", lambda _e: btn.config(fg=TEXT))
            btn.bind("<Leave>", lambda _e: btn.config(fg=MUTED))

        make_button("−", -1, 0)
        self.qty_lbl = Label(inner, 
                             text="1", 
                             font=(FONT, 12, "bold"), 
                             fg=TEXT, 
                             bg=FIELD, 
                             width=3)
        self.qty_lbl.grid(row=0, column=1, sticky="nsew")
        make_button("+", 1, 2)
        return border

    def _change_quantity(self, delta):
        self.quantity = max(1, min(10, self.quantity + delta))
        self.qty_lbl.config(text=str(self.quantity))

    def setup_ui(self):
        self._style()

        body = Frame(self.frame, bg=BG_DARK)
        body.pack(fill=BOTH, expand=True, padx=40, pady=28)

        card_border = Frame(body, bg=BORDER)
        card_border.pack(fill=X)
        card = Frame(card_border, bg=SURFACE)
        card.pack(fill=BOTH, expand=True, padx=1, pady=1)

        form = Frame(card, bg=SURFACE)
        form.pack(fill=X, padx=28, pady=(24, 12))
        form.columnconfigure(0, weight=1)

        self._caption(form, "Hospital name", 0)
        hospitals = [h["name"] for h in get_hospitals()]
        self.combo_hospital = ttk.Combobox(
            form,
            values=hospitals,
            state="readonly",
            font=(FONT, 11),
        )
        self.combo_hospital.grid(row=1, column=0, sticky="nsew", padx=(0, 16))
        if hospitals:
            self.combo_hospital.current(0)

        self._caption(form, "Blood group needed", 1)
        self.combo_group = ttk.Combobox(form, 
                                        values=self.blood_groups, 
                                        state="readonly",
                                        font=(FONT, 11), 
                                        width=10, 
                                        justify="center")
        self.combo_group.grid(row=1, column=1, sticky="nsew", padx=(0, 16))
        self.combo_group.bind("<<ComboboxSelected>>", self.show_compatibility)

        self._caption(form, "Quantity", 2)
        self._stepper(form).grid(row=1, column=2, sticky="nsew", padx=(0, 16))

        self.btn_match = Button(form, 
                                text="Match and issue", 
                                bg=ACCENT, 
                                fg="white",
                                font=(FONT, 11, "bold"), 
                                relief=FLAT, bd=0,
                                activebackground="#BE123C", 
                                activeforeground="white",
                                cursor="hand2", 
                                padx=18, 
                                command=self.process_request)
        self.btn_match.grid(row=1, column=3, sticky="nsew")
        self.btn_match.bind("<Enter>", lambda _e: self.btn_match.config(bg=ACCENT_HOVER))
        self.btn_match.bind("<Leave>", lambda _e: self.btn_match.config(bg=ACCENT))

        message = Frame(card, bg=SURFACE)
        message.pack(fill=X, padx=28, pady=(0, 20))
        self.hint_lbl = Label(message, 
                              text="Choose a blood group to see which units can be used.",
                              font=(FONT, 10), 
                              fg=MUTED, 
                              bg=SURFACE, 
                              anchor="w")
        self.hint_lbl.pack(side=LEFT)
        self.lbl_status = Label(message, 
                                text="", 
                                font=(FONT, 10, "bold"), 
                                bg=SURFACE, 
                                anchor="e")
        self.lbl_status.pack(side=RIGHT)

        heading = Frame(body, bg=BG_DARK)
        heading.pack(fill=X, pady=(26, 10))
        Label(heading, 
              text="Matched units", 
              font=(FONT, 14, "bold"), 
              fg=TEXT,
              bg=BG_DARK).pack(side=LEFT)
        Label(heading, 
              text="Earliest expiry is issued first", 
              font=(FONT, 10), 
              fg=MUTED,
              bg=BG_DARK).pack(side=LEFT, padx=(12, 0), pady=(3, 0))

        border = Frame(body, bg=BORDER)
        border.pack(fill=BOTH, expand=True)
        holder = Frame(border, bg=SURFACE)
        holder.pack(fill=BOTH, expand=True, padx=1, pady=1)

        columns = ("Unit ID", "Blood Group", "Expiry Date", "Days Left")
        self.tree = ttk.Treeview(holder, columns=columns, show="headings", selectmode="browse")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130, minwidth=80, anchor=CENTER, stretch=True)

        self.tree.tag_configure("ok", background=SURFACE, foreground=TEXT)
        self.tree.tag_configure("near", background=NEAR_BG, foreground=NEAR_FG)

        scroll = ttk.Scrollbar(holder, 
                               orient=VERTICAL, 
                               command=self.tree.yview,
                               style="Dark.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        self.empty_lbl = Label(holder, 
                               text="Matched units will appear here.",
                               font=(FONT, 12), 
                               fg=MUTED, 
                               bg=SURFACE)
        self.empty_lbl.place(relx=0.5, rely=0.4, anchor=CENTER)

    def show_compatibility(self, event=None):
        group = self.combo_group.get()
        groups = self.compatibility.get(group, [])
        self.hint_lbl.config(text=f"{group} can receive: {', '.join(groups)}")

    def process_request(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        hospital = self.combo_hospital.get().strip()
        requested_group = self.combo_group.get()

        if hospital == "" or requested_group == "":
            self.lbl_status.config(text="Enter a hospital name and choose a blood group.", fg=ERROR)
            self.empty_lbl.config(text="Matched units will appear here.")
            self.empty_lbl.place(relx=0.5, rely=0.4, anchor=CENTER)
            return

        try:
            first_unit = find_best_compatible_unit(requested_group)
        except RuntimeError as error:
            self.lbl_status.config(text=str(error), fg=ERROR)
            return
        
        if not first_unit:
            self.lbl_status.config(text="No compatible units in stock.", fg=ERROR)
            self.empty_lbl.config(text="No compatible units are available right now.")
            self.empty_lbl.place(relx=0.5, rely=0.4, anchor=CENTER)
            return

        hospitals = get_hospitals()
        hospital_id = hospitals[0]["hospital_id"] if hospitals else 1
        for h in hospitals:
            if h["name"].lower() == hospital.lower():
                hospital_id = h["hospital_id"]
                break

        request_id = create_request(hospital_id, hospital, requested_group, "Whole Blood", self.quantity, "Normal", self.user_id)

        today = datetime.date.today()
        allocated = []
        best = first_unit

        self.empty_lbl.place_forget()
        while best and len(allocated) < self.quantity:
            allocate_unit_to_request(request_id, best["unit_id"], self.user_id)
            allocated.append(best)

            try:
                expiry = datetime.datetime.strptime(best["expiry_date"], "%Y-%m-%d").date()
                days_left = (expiry - today).days
            except (ValueError, TypeError):
                days_left = None

            tag = "near" if days_left is not None and days_left <= 7 else "ok"
            shown_days = "" if days_left is None else days_left
            self.tree.insert(
                "",
                END,
                values=(best["unit_id"], best["blood_type"], best["expiry_date"], shown_days),
                tags=(tag,),
            )

            if len(allocated) < self.quantity:
                best = find_best_compatible_unit(requested_group)

        log_action(self.user_id, self.username, self.role, "Issue Blood",
                   f"Issued {len(allocated)} {requested_group} unit(s) to {hospital}")

        if len(allocated) < self.quantity:
            self.lbl_status.config(
                text=f"Issued {len(allocated)} of {self.quantity} units. Stock ran out.", fg=NEAR_FG)
        else:
            self.lbl_status.config(
                text=f"Issued {len(allocated)} unit(s) to {hospital}.", fg=SUCCESS)