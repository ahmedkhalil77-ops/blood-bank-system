from tkinter import *
from tkinter import ttk
from hashlib import sha256

#colors
BG_DARK = "#14070B"
BRAND = "#9B1230"
BRAND_RING = "#AC1A39"
ACCENT = "#E11D48"
ACCENT_HOVER = "#F43F5E"
FIELD = "#22101A"
BORDER = "#3A1B28"
TEXT = "#F7ECEE"
MUTED = "#9C8389"
SUCCESS = "#3DDC97"
ERROR = "#FF8095"
FONT = "Segoe UI"

class Field(Frame):

    def __init__(self, master, placeholder, secret=False):
        super().__init__(master, bg=BORDER)
        self.placeholder = placeholder
        self.secret = secret
        self.revealed = False
        self.showing_placeholder = False

        inner = Frame(self, bg=FIELD)
        inner.pack(fill=BOTH, expand=True, padx=1, pady=1)

        self.entry = Entry(inner,
                           font=(FONT, 12),
                           bg=FIELD,
                           fg=MUTED,
                           relief=FLAT,
                           bd=0,
                           highlightthickness=0,
                           insertbackground=TEXT)
        self.entry.pack(side=LEFT, fill=X, expand=True, padx=(14, 6), ipady=10)

        if secret:
            self.toggle = Label(inner,
                                text="Show",
                                font=(FONT, 9), 
                                fg=MUTED,
                                bg=FIELD, 
                                cursor="hand2")
            self.toggle.pack(side=RIGHT, padx=(0, 14))
            self.toggle.bind("<Button-1>", self._toggle_reveal)

        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)
        self._put_placeholder()

    def _put_placeholder(self):
        self.entry.delete(0, END)
        self.entry.insert(0, self.placeholder)
        self.entry.config(fg=MUTED, show="")
        self.showing_placeholder = True

    def _focus_in(self, _event):
        self.config(bg=ACCENT)
        if self.showing_placeholder:
            self.entry.delete(0, END)
            self.entry.config(fg=TEXT, show=("" if (not self.secret or self.revealed) else "•"))
            self.showing_placeholder = False

    def _focus_out(self, _event):
        self.config(bg=BORDER)
        if not self.entry.get():
            self._put_placeholder()

    def _toggle_reveal(self, _event):
        self.revealed = not self.revealed
        self.toggle.config(text="Hide" if self.revealed else "Show")
        if not self.showing_placeholder:
            self.entry.config(show="" if self.revealed else "•")

    def value(self):
        return "" if self.showing_placeholder else self.entry.get()




class login_screen:
    def __init__(self, window=None):
        self.window = window or Tk()
        self.role = StringVar(value="Staff")

    def center_window(self, window, width, height):
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f"{width}x{height}+{x}+{y}")

    def _draw_brand_panel(self, canvas, w, h):
        cx, cy = w // 2, h // 2 - 40

        for r in (230, 170, 115):
            canvas.create_oval((cx - r, cy - r, cx + r, cy + r), outline=BRAND_RING, width=1)

        canvas.create_oval((cx - 48, cy - 28, cx + 48, cy + 68), fill="white", outline="white")
        canvas.create_polygon((cx, cy - 90, cx - 41, cy - 6, cx + 41, cy - 6),
                              fill="white", outline="white")

        canvas.create_rectangle((cx - 5, cy + 4, cx + 5, cy + 50), fill=BRAND, outline=BRAND)
        canvas.create_rectangle((cx - 23, cy + 22, cx + 23, cy + 32), fill=BRAND, outline=BRAND)

        canvas.create_text((cx, cy + 135),
                            text="Blood Sync",
                            fill="white",
                            font=(FONT, 30, "bold"))

        canvas.create_text((cx, cy + 175),
                            text="Connecting donations\nto those in need",
                            fill="#F3C4CE", 
                            font=(FONT, 12), 
                            justify=CENTER)

    def _set_role(self, role):
        self.role.set(role)
        self._refresh_roles()

    def _refresh_roles(self):
        for name, lbl in self.role_buttons.items():
            if name == self.role.get():
                lbl.config(bg=ACCENT, fg="white")
            else:
                lbl.config(bg=FIELD, fg=MUTED)

    def on_enter_btn(self, _e):
        self.login_btn.config(bg=ACCENT_HOVER)

    def on_leave_btn(self, _e):
        self.login_btn.config(bg=ACCENT)

    def attempt_login(self, event=None):
        self.error_lbl.config(text="")
        username = self.ent_user.value()
        password = self.ent_pass.value()
        role = self.role.get()

        if not username or not password:
            self.error_lbl.config(text="Enter both your username and password.", fg=ERROR)
            return

        entered_hash = sha256(password.encode()).hexdigest()
        secure_pass = "15e2b0d3c33891ebb0f1ef609ec419420c20e320ce94c65fbc8c3312448eb225"

        if entered_hash == secure_pass and (
            (username == "admin" and role == "Admin") or
            (username == "staff" and role == "Staff")
        ):
            self.error_lbl.config(text="Signed in. Opening dashboard…", fg=SUCCESS)
            self.window.after(500, lambda: self.open_dashboard(username, role))
        else:
            self.error_lbl.config(text="Username, password or role is incorrect.", fg=ERROR)


    def open_dashboard(self, username, role):
        for widget in self.window.winfo_children():
            widget.destroy()
        from GUI.dashboard import Dashboard_screen
        dash_app = Dashboard_screen(self.window)
        dash_app.setup_ui(username, role)


    def setup_ui(self):
        W, H, LEFT_W = 900, 580, 380
        self.window.title("Blood Sync")
        self.window.configure(background=BG_DARK)
        self.window.resizable(False, False)
        try:
            icon = PhotoImage(file="TestIcon.png")
            self.window.iconphoto(True, icon)
        except Exception:
            pass

        brand = Canvas(self.window, 
                       width=LEFT_W, 
                       height=H, 
                       bg=BRAND, 
                       highlightthickness=0)
        brand.place(x=0, y=0)
        self._draw_brand_panel(brand, LEFT_W, H)


        form = Frame(self.window, bg=BG_DARK)
        form.place(x=LEFT_W, y=0, width=W - LEFT_W, height=H)

        col = Frame(form, bg=BG_DARK)
        col.place(relx=0.5, rely=0.5, anchor=CENTER, width=340)

        Label(col,
              text="Welcome back",
              font=(FONT, 24, "bold"),
              fg=TEXT,
              bg=BG_DARK,
              anchor="w").pack(fill=X)

        Label(col,
              text="Sign in to manage donors and requests.",
              font=(FONT, 11),
              fg=MUTED,
              bg=BG_DARK,
              anchor="w").pack(fill=X, pady=(4, 28))

        Label(col,
              text="Username",
              font=(FONT, 10, "bold"),
              fg=MUTED,
              bg=BG_DARK,
              anchor="w").pack(fill=X, pady=(0, 6))
        

        self.ent_user = Field(col, "Enter your username")
        self.ent_user.pack(fill=X)


        Label(col, 
              text="Password", 
              font=(FONT, 10, "bold"), 
              fg=MUTED,
              bg=BG_DARK, 
              anchor="w").pack(fill=X, pady=(18, 6))


        self.ent_pass = Field(col, "Enter your password", secret=True)
        self.ent_pass.pack(fill=X)


        Label(col, 
              text="Sign in as", 
              font=(FONT, 10, "bold"), 
              fg=MUTED,
              bg=BG_DARK, 
              anchor="w").pack(fill=X, pady=(18, 6))

        seg = Frame(col, bg=BORDER)
        seg.pack(fill=X)
        seg_inner = Frame(seg, bg=BORDER)
        seg_inner.pack(fill=X, padx=1, pady=1)
        seg_inner.columnconfigure((0, 1), weight=1, uniform="role")

        self.role_buttons = {}
        for i, name in enumerate(("Staff", "Admin")):
            lbl = Label(seg_inner,
                        text=name, 
                        font=(FONT, 11, "bold"),
                        cursor="hand2",
                        pady=9)

            lbl.grid(row=0,
                     column=i, 
                     sticky="ew",
                     padx=(0, 1)
                  if i == 0 else 0)

            lbl.bind("<Button-1>", 
                     lambda _e, 
                     n=name: 
                     self._set_role(n))

            self.role_buttons[name] = lbl

        self._refresh_roles()
         

        self.login_btn = Button(col, 
                                text="Sign in",
                                command=self.attempt_login,
                                font=(FONT, 12, "bold"), 
                                bg=ACCENT,
                                fg="white",
                                relief=FLAT,
                                bd=0, 
                                activebackground="#BE123C",
                                activeforeground="white", 
                                cursor="hand2")

        self.login_btn.pack(fill=X, pady=(26, 0), ipady=9)
        self.login_btn.bind("<Enter>", self.on_enter_btn)
        self.login_btn.bind("<Leave>", self.on_leave_btn)


        self.error_lbl = Label(col,
                               text="",
                               font=(FONT, 10), 
                               bg=BG_DARK,
                               anchor="w",
                               justify=LEFT,
                               wraplength=340)
        self.error_lbl.pack(fill=X, pady=(14, 0))

        self.window.bind("<Return>", self.attempt_login)
        self.center_window(self.window, W, H)

    def run(self):
        self.setup_ui()
        self.window.mainloop()

if __name__ == "__main__":
    login_screen().run()