from tkinter import *
from tkinter.font import BOLD
from tkinter import ttk
from tkinter import messagebox
from backend.donor_service import (
    search_donors,
    register_donor,
    update_donor_contact,
    remove_donor,
    get_eligibility,
)

#colors and fonts

BG = "#1A0004"
FORM_BG = "#2A0C16"
FIELD_BG = "#3A1520"
LABEL_FG = "#A0A0A0"


class Donor_screen:
    def __init__(self, parent_frame, user_id=1, username="admin", role="Admin"):
        self.user_id = user_id
        self.username = username
        self.role = role

        self.frame = Frame(parent_frame, bg=BG)
        self.frame.pack(fill=BOTH, expand=True)

        self.setup_ui()
        self.update_table(search_donors())


    def _label(self, parent, text, x, y, bg=FORM_BG):
        Label(parent, text=text, bg=bg, fg=LABEL_FG,
              font=("Segoe UI", 10, BOLD)).place(x=x, y=y)

    def _entry(self, parent, x, y, width, height=35):
        entry = Entry(parent, bg=FIELD_BG, fg="white", relief=FLAT,
                      insertbackground="white", font=("Segoe UI", 11),
                      highlightthickness=0)
        entry.place(x=x, y=y, width=width, height=height)
        return entry

    def _button(self, text, bg, active_bg, x, width, command):
        btn = Button(self.form_frame, text=text, bg=bg, fg="white",
                     font=("Segoe UI", 10, BOLD), relief=FLAT,
                     activebackground=active_bg, activeforeground="white",
                     cursor="hand2", command=command)
        btn.place(x=x, y=90, width=width, height=35)
        return btn

    def setup_ui(self):
        Label(self.frame, text="Donor Management", font=("Segoe UI", 24, BOLD),
              fg="white", bg=BG).place(x=40, y=30)

        self.form_frame = Frame(self.frame, bg=FORM_BG,
                                highlightbackground="#4A1525", highlightthickness=1)
        self.form_frame.place(x=40, y=90, width=880, height=140)

        self._label(self.form_frame, "NAME", 30, 25)
        self.ent_name = self._entry(self.form_frame, 30, 50, 180)

        self._label(self.form_frame, "PHONE", 240, 25)
        self.ent_phone = self._entry(self.form_frame, 240, 50, 180)

        self._label(self.form_frame, "BLOOD GROUP", 450, 25)
        self.blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=FIELD_BG, background=FORM_BG,
                        foreground="white", arrowcolor="white", bordercolor=FORM_BG)
        style.map("TCombobox",
                  fieldbackground=[("readonly", FIELD_BG)],
                  foreground=[("readonly", "white")],
                  selectbackground=[("readonly", FIELD_BG)])

        self.combo_blood = ttk.Combobox(self.form_frame, values=self.blood_groups,
                                        state="readonly", font=("Segoe UI", 11),
                                        style="TCombobox", justify="center")
        self.combo_blood.place(x=450, y=50, width=150, height=35)

        self._label(self.form_frame, "CITY", 630, 25)
        self.ent_city = self._entry(self.form_frame, 630, 50, 180)

        self.btn_edit = self._button("Edit Donor", "#4A1D2A", "#612536", 390, 105, self.edit_donor)
        self.btn_delete = self._button("Delete Donor", "#7F1D1D", "#991B1B", 510, 105, self.delete_donor)
        self.btn_clear = self._button("Clear Form", FIELD_BG, "#4A1A28", 630, 100, self.clear_form)
        self.btn_add = self._button("Add Donor", "#FF1A40", "#D10023", 750, 100, self.add_donor)

        self._label(self.frame, "Search:", 40, 260, bg=BG)
        self.ent_search = self._entry(self.frame, 100, 258, 250, height=30)
        self.ent_search.bind("<KeyRelease>", self.search_and_filter)

        self._label(self.frame, "Filter:", 380, 260, bg=BG)
        self.combo_filter = ttk.Combobox(self.frame, values=["All"] + self.blood_groups,
                                         state="readonly", font=("Segoe UI", 11),
                                         style="TCombobox", justify="center")
        self.combo_filter.set("All")
        self.combo_filter.place(x=430, y=258, width=100, height=30)
        self.combo_filter.bind("<<ComboboxSelected>>", self.search_and_filter)

        Label(self.frame, text="Tip: Double-click any donor to check 90-day eligibility",
              bg=BG, fg="#F5C451", font=("Segoe UI", 9, "italic")).place(x=560, y=263)

        style.configure("Treeview", background=FORM_BG, foreground="white",
                        fieldbackground=FORM_BG, rowheight=35,
                        font=("Segoe UI", 10), borderwidth=0)
        style.configure("Treeview.Heading", background=FIELD_BG, foreground=LABEL_FG,
                        font=("Segoe UI", 10, BOLD), relief=FLAT, borderwidth=0)
        style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

        columns = ("ID", "Name", "Phone", "Blood Group", "City")
        widths = {"ID": 50, "Name": 200, "Phone": 200, "Blood Group": 150, "City": 200}
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths[col], anchor=CENTER)

        self.tree.place(x=40, y=310, width=880, height=300)
        self.tree.bind("<Double-1>", self.show_donor_eligibility)
        self.tree.bind("<<TreeviewSelect>>", self.fill_form_from_selection)



    def add_donor(self):
        try:
            register_donor(self.ent_name.get(), self.ent_phone.get(), self.combo_blood.get(),
                           self.ent_city.get(), self.user_id, self.username, self.role)
        except ValueError as error:
            messagebox.showwarning("Cannot Add Donor", str(error))
            return
        self.update_table(search_donors())
        self.clear_form()

    def clear_form(self):
        self.ent_name.delete(0, END)
        self.ent_phone.delete(0, END)
        self.ent_city.delete(0, END)
        self.combo_blood.set("")

    def update_table(self, data_to_display):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for donor in data_to_display:
            self.tree.insert("", END, values=(
                donor["donor_id"],
                donor["full_name"],
                donor["phone"],
                donor["blood_type"],
                donor["city"],
            ))

    def search_and_filter(self, event=None):
        search_text = self.ent_search.get().strip()
        selected_group = self.combo_filter.get() or "All"
        self.update_table(search_donors(search_text, selected_group))

    def show_donor_eligibility(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
        donor_id = int(self.tree.item(selected[0], "values")[0])
        status = get_eligibility(donor_id)
        if status is None:
            return

        name = status["name"]
        if status["last_donation_date"] is None:
            messagebox.showinfo("Eligibility Status",
                                f"{name}\nStatus: Eligible (No prior donation recorded).")
            return

        details = f"{name}\nLast Donation: {status['last_donation_date']} ({status['days_since']} days ago)\n"
        if status["eligible"]:
            messagebox.showinfo("Eligibility Status", details + "Status: Eligible to Donate!")
        else:
            messagebox.showwarning("Eligibility Status",
                                   details + f"Status: Not Eligible (Wait {status['days_remaining']} more days)")

    def fill_form_from_selection(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.clear_form()
        self.ent_name.insert(0, values[1])
        self.ent_phone.insert(0, values[2])
        self.combo_blood.set(values[3])
        self.ent_city.insert(0, values[4])

    def edit_donor(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a donor from the table first.")
            return

        values = self.tree.item(selected[0], "values")
        donor_id, name = int(values[0]), values[1]

        try:
            update_donor_contact(donor_id, self.ent_phone.get(), self.ent_city.get(),
                                 self.user_id, self.username, self.role)
        except ValueError as error:
            messagebox.showwarning("Cannot Update", str(error))
            return

        self.update_table(search_donors())
        self.clear_form()
        messagebox.showinfo("Updated", f"Donor '{name}' updated successfully.")

    def delete_donor(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a donor from the table first.")
            return

        values = self.tree.item(selected[0], "values")
        donor_id, name = int(values[0]), values[1]

        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{name}'?"):
            return

        try:
            remove_donor(donor_id, self.user_id, self.username, self.role)
        except ValueError as error:
            messagebox.showerror("Cannot Delete", str(error))
            return

        self.update_table(search_donors())
        self.clear_form()