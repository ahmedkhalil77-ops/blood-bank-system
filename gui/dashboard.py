from tkinter import *

#colors and fonts
SIDEBAR = "#1B0A12"
BG_DARK = "#14070B"
SURFACE = "#22101A"
HOVER = "#2A1520"
BORDER = "#3A1B28"
ACCENT = "#E11D48"
TEXT = "#F7ECEE"
MUTED = "#9C8389"
FONT = "Segoe UI"

class NavItem(Frame):
    def __init__(self, master, text, command):
        super().__init__(master,
                         bg=SIDEBAR,
                         cursor="hand2")
        self.command = command
        self.active = False

        self.bar = Frame(self,
                         bg=SIDEBAR,
                         width=3)
        self.bar.pack(side=LEFT, fill=Y)

        self.label = Label(self,
                           text=text,
                           font=(FONT, 12),
                           fg=MUTED,
                           bg=SIDEBAR,
                           anchor="w",
                           padx=20,
                           pady=11)
        self.label.pack(side=LEFT, fill=X, expand=True)

        for widget in (self, self.label):
            widget.bind("<Enter>", lambda _e: self._paint(True))
            widget.bind("<Leave>", lambda _e: self._paint(False))
            widget.bind("<Button-1>", lambda _e: self.command())

    def _paint(self, hover=False):
        if self.active:
            bg, bar, fg = SURFACE, ACCENT, TEXT
        elif hover:
            bg, bar, fg = HOVER, HOVER, TEXT
        else:
            bg, bar, fg = SIDEBAR, SIDEBAR, MUTED
        self.config(bg=bg)
        self.bar.config(bg=bar)
        self.label.config(bg=bg,
                          fg=fg,
                          font=(FONT, 12, "bold") if self.active else (FONT, 12))

    def set_active(self, value):
        self.active = value
        self._paint(False)


class Dashboard_screen:
    PAGES = {
        "Donors": ("Donors", "Register and manage people who give blood."),
        "Inventory": ("Inventory", "Track blood units by type and expiry."),
        "Requests": ("Requests", "Review and fulfil hospital requests."),
        "Reports": ("Reports", "See donation and stock summaries."),
        "History": ("History", "View system activity log (Admin only)."),
    }

    def __init__(self, root):
        self.window = root
        self.nav_items = {}

    def center_window(self, window, width, height):
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f"{width}x{height}+{x}+{y}")

    def clear_content(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()

    def _select(self, name):
        for key, item in self.nav_items.items():
            item.set_active(key == name)
        if name == "Home":
            self.title_lbl.config(text="Dashboard")
            self.subtitle_lbl.config(text="Your overview of today.")
        else:
            title, subtitle = self.PAGES[name]
            self.title_lbl.config(text=title)
            self.subtitle_lbl.config(text=subtitle)

    def show_home(self):
        self._select("Home")
        self.clear_content()
        self._build_home()

    def show_donors(self):
        self._select("Donors")
        self.clear_content()
        from gui.donor_screen import Donor_screen
        Donor_screen(self.content_area, self.user_id, self.username, self.role)

    def show_inventory(self):
        self._select("Inventory")
        self.clear_content()
        from gui.inventory_screen import Inventory_screen
        Inventory_screen(self.content_area)

    def show_requests(self):
        self._select("Requests")
        self.clear_content()
        from gui.requests_screen import Requests_screen
        Requests_screen(self.content_area, self.user_id, self.username, self.role)

    def show_reports(self):
        self._select("Reports")
        self.clear_content()
        from gui.reports_screen import Reports_screen
        Reports_screen(self.content_area, self.user_id, self.username, self.role)

    def show_history(self):
        if self.role != "Admin":
            return
        self._select("History")
        self.clear_content()
        from gui.history_screen import History_screen
        History_screen(self.content_area)

    def logout(self):
        from backend.audit_service import log_action
        log_action(self.user_id, self.username, self.role, "Logout", "User signed out")
        self.main_frame.destroy()
        self.window.minsize(1, 1)  # the login window is smaller than the dashboard's minimum size
        from gui.login import login_screen
        login_screen(self.window).setup_ui()

    def _build_home(self):
        wrap = Frame(self.content_area, bg=BG_DARK)
        wrap.pack(fill=BOTH, expand=True, padx=40, pady=32)

        greeting = Frame(wrap, bg=BG_DARK)
        greeting.pack(fill=X)

        Label(greeting,
              text=f"Welcome back, {self.username.capitalize()}",
              font=(FONT, 22, "bold"),
              fg=TEXT,
              bg=BG_DARK).pack(side=LEFT)

        Label(greeting,
              text=self.role,
              font=(FONT, 10, "bold"),
              fg="white",
              bg=ACCENT,
              padx=12,
              pady=3).pack(side=LEFT, padx=(14, 0))



        Label(wrap,
              text="Jump straight into the work you need to do.",
              font=(FONT, 11),
              fg=MUTED,
              bg=BG_DARK,
              anchor="w").pack(fill=X, pady=(6, 26))

        grid = Frame(wrap, bg=BG_DARK)
        grid.pack(fill=BOTH, expand=True)
        grid.columnconfigure((0, 1), weight=1, uniform="tile")
        grid.rowconfigure((0, 1), weight=1, uniform="tile")


        actions = {
            "Donors": self.show_donors,
            "Inventory": self.show_inventory,
            "Requests": self.show_requests,
            "Reports": self.show_reports,
        }
        for i, (name, command) in enumerate(actions.items()):
            self._make_tile(grid, name, self.PAGES[name][1], command).grid(

                row=i // 2, column=i % 2, sticky="nsew",
                padx=(0, 10) if i % 2 == 0 else (10, 0),
                pady=(0, 10) if i // 2 == 0 else (10, 0)
                )

    def _make_tile(self, master, title, description, command):
        border = Frame(master, bg=BORDER, cursor="hand2")
        body = Frame(border, bg=SURFACE, cursor="hand2")
        body.pack(fill=BOTH, expand=True, padx=1, pady=1)

        name = Label(body,
                     text=title,
                     font=(FONT, 16, "bold"),
                     fg=TEXT,
                     bg=SURFACE,
                     anchor="w",
                     cursor="hand2")
        name.pack(fill=X, padx=24, pady=(26, 6))


        desc = Label(body,
                     text=description,
                     font=(FONT, 11),
                     fg=MUTED,
                     bg=SURFACE,
                     anchor="w",
                     justify=LEFT,
                     wraplength=260,
                     cursor="hand2")
        desc.pack(fill=X, padx=24)

        def enter(_e):
            border.config(bg=ACCENT)

        def leave(_e):
            border.config(bg=BORDER)

        for widget in (border, body, name, desc):
            widget.bind("<Enter>", enter)
            widget.bind("<Leave>", leave)
            widget.bind("<Button-1>", lambda _e: command())
        return border

    def _build_sidebar(self):
        self.sidebar = Frame(self.main_frame, bg=SIDEBAR, width=240)
        self.sidebar.pack(side=LEFT, fill=Y)
        self.sidebar.pack_propagate(False)

        brand = Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill=X, padx=22, pady=(30, 28))

        logo = Canvas(brand,
                      width=34,
                      height=40,
                      bg=SIDEBAR,
                      highlightthickness=0)
        logo.pack(side=LEFT)

        logo.create_oval(3, 12, 31, 38, fill=ACCENT, outline=ACCENT)
        logo.create_polygon(17, 1, 5, 22, 29, 22, fill=ACCENT, outline=ACCENT)
        logo.create_rectangle(15, 17, 19, 33, fill="white", outline="white")
        logo.create_rectangle(9, 23, 25, 27, fill="white", outline="white")


        Label(brand,
              text="Blood Sync",
              font=(FONT, 16, "bold"),
              fg=TEXT,
              bg=SIDEBAR).pack(side=LEFT, padx=(10, 0))

        self.nav_items["Home"] = NavItem(self.sidebar, "Overview", self.show_home)
        self.nav_items["Donors"] = NavItem(self.sidebar, "Donors", self.show_donors)
        self.nav_items["Inventory"] = NavItem(self.sidebar, "Inventory", self.show_inventory)
        self.nav_items["Requests"] = NavItem(self.sidebar, "Requests", self.show_requests)
        self.nav_items["Reports"] = NavItem(self.sidebar, "Reports", self.show_reports)
        if self.role == "Admin":
            self.nav_items["History"] = NavItem(self.sidebar, "History", self.show_history)
        for item in self.nav_items.values():
            item.pack(fill=X, pady=1)

        footer = Frame(self.sidebar, bg=SIDEBAR)
        footer.pack(side=BOTTOM, fill=X, padx=20, pady=24)

        self.btn_logout = Button(footer,
                                 text="Log out",
                                 command=self.logout,
                                 font=(FONT, 11, "bold"),
                                 bg=SURFACE,
                                 fg=TEXT,
                                 relief=FLAT,
                                 bd=0,
                                 activebackground=ACCENT,
                                 activeforeground="white",
                                 cursor="hand2")
        self.btn_logout.pack(side=BOTTOM, fill=X, pady=(18, 0), ipady=8)
        self.btn_logout.bind("<Enter>", lambda _e: self.btn_logout.config(bg=ACCENT))
        self.btn_logout.bind("<Leave>", lambda _e: self.btn_logout.config(bg=SURFACE))

        Frame(footer, bg=BORDER, height=1).pack(side=TOP, fill=X, pady=(0, 18))

        user = Frame(footer, bg=SIDEBAR)
        user.pack(side=TOP, fill=X)

        avatar = Canvas(user, width=40, height=40, bg=SIDEBAR, highlightthickness=0)
        avatar.pack(side=LEFT)
        avatar.create_oval(1, 1, 39, 39, fill=ACCENT, outline=ACCENT)
        avatar.create_text(20, 20,
                           text=(self.username[:1] or "?").upper(),
                           fill="white",
                           font=(FONT, 14, "bold"))

        who = Frame(user, bg=SIDEBAR)
        who.pack(side=LEFT, padx=(12, 0))
        Label(who,
              text=self.username.capitalize(),
              font=(FONT, 11, "bold"),
              fg=TEXT,
              bg=SIDEBAR,
              anchor="w").pack(fill=X)
        Label(who,
              text=self.role,
              font=(FONT, 10),
              fg=MUTED,
              bg=SIDEBAR,
              anchor="w").pack(fill=X)


    def setup_ui(self, username="", role="", user_id=1):
        self.username = username
        self.role = role
        self.user_id = user_id

        self.window.unbind("<Return>")
        self.window.resizable(True, True)
        self.window.minsize(900, 600)
        self.center_window(self.window, 1100, 720)
        self.window.configure(background=BG_DARK)

        self.main_frame = Frame(self.window, bg=BG_DARK)
        self.main_frame.pack(fill=BOTH, expand=True)

        self._build_sidebar()

        right = Frame(self.main_frame, bg=BG_DARK)
        right.pack(side=RIGHT, fill=BOTH, expand=True)

        header = Frame(right, bg=BG_DARK)
        header.pack(fill=X, padx=40, pady=(28, 18))


        self.title_lbl = Label(header,
                               text="",
                               font=(FONT, 20, "bold"),
                               fg=TEXT,
                               bg=BG_DARK,
                               anchor="w")
        self.title_lbl.pack(fill=X)

        self.subtitle_lbl = Label(header,
                                  text="",
                                  font=(FONT, 11),
                                  fg=MUTED,
                                  bg=BG_DARK,
                                  anchor="w")
        self.subtitle_lbl.pack(fill=X, pady=(2, 0))

        Frame(right, bg=BORDER, height=1).pack(fill=X)
        self.content_area = Frame(right, bg=BG_DARK)
        self.content_area.pack(fill=BOTH, expand=True)

        self.show_home()
