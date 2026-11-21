from tkinter import *
from tkinter.font import BOLD
from tkinter import ttk
import shared_data

class Donor_screen:
    def __init__(self, parent_frame):
        self.frame = Frame(parent_frame, bg="#1A0004")
        self.frame.pack(fill=BOTH, expand=True)
        
        self.setup_ui()
        self.update_table(shared_data.donors_list)

    def setup_ui(self):
        self.page_lbl = Label(self.frame, 
                              text="Donor Management",
                              font=("Segoe UI", 24, BOLD),
                              fg="white",
                              bg="#1A0004")
        self.page_lbl.place(x=40, y=30)

        self.form_frame = Frame(self.frame,
                                bg="#2A0C16",
                                highlightbackground="#4A1525", 
                                highlightthickness=1)
        self.form_frame.place(x=40, y=90, width=880, height=140)

        Label(self.form_frame,
              text="NAME",
              bg="#2A0C16",
              fg="#A0A0A0",
          font=("Segoe UI", 10, BOLD)).place(x=30, y=25)

        self.ent_name = Entry(self.form_frame,
                              bg="#3A1520",
                              fg="white",
                              relief=FLAT,
                              insertbackground="white", 
                              font=("Segoe UI", 11),
                              highlightthickness=0)
        self.ent_name.place(x=30, y=50, width=180, height=35)

        Label(self.form_frame,
              text="PHONE",
              bg="#2A0C16",
              fg="#A0A0A0",
              font=("Segoe UI", 10, BOLD)).place(x=240, y=25)
        self.ent_phone = Entry(self.form_frame,
                               bg="#3A1520",
                               fg="white",
                               relief=FLAT,
                               insertbackground="white",
                               font=("Segoe UI", 11), 
                               highlightthickness=0)
        self.ent_phone.place(x=240, y=50, width=180, height=35)

        Label(self.form_frame,
              text="BLOOD GROUP",
              bg="#2A0C16",
              fg="#A0A0A0",
              font=("Segoe UI", 10, BOLD)).place(x=450, y=25)

        self.blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TCombobox", 
                         fieldbackground="#3A1520",
                         background="#2A0C16",
                         foreground="white",
                         arrowcolor="white",
                         bordercolor="#2A0C16")

        style.map('TCombobox',
                  fieldbackground=[('readonly', '#3A1520')],
                  foreground=[('readonly', 'white')],
                  selectbackground=[('readonly', '#3A1520')])

        self.combo_blood = ttk.Combobox(self.form_frame,
                                        values=self.blood_groups,
                                        state="readonly",
                                        font=("Segoe UI", 11),
                                        style="TCombobox",
                                        justify="center")
        self.combo_blood.place(x=450, y=50, width=150, height=35)

        Label(self.form_frame,
              text="CITY",
              bg="#2A0C16", 
              fg="#A0A0A0", 
              font=("Segoe UI", 10, BOLD)).place(x=630, y=25)
        self.ent_city = Entry(self.form_frame,
                              bg="#3A1520",
                              fg="white", 
                              relief=FLAT,
                              insertbackground="white",
                              font=("Segoe UI", 11),
                              highlightthickness=0)
        self.ent_city.place(x=630, y=50, width=180, height=35)


        self.btn_add = Button(self.form_frame,
                             text="Add Donor",
                             bg="#FF1A40",
                             fg="white",
                             font=("Segoe UI", 10, BOLD),
                             relief=FLAT,
                             activebackground="#D10023",
                             activeforeground="white",
                             cursor="hand2",
                             command=self.add_donor)
        self.btn_add.place(x=750, y=90, width=100, height=35)
        self.btn_clear = Button(self.form_frame,
                               text="Clear Form", 
                               bg="#3A1520", 
                               fg="white",
                               font=("Segoe UI", 10, BOLD),
                               relief=FLAT,
                               activebackground="#4A1A28",
                               activeforeground="white",
                               cursor="hand2", 
                               command=self.clear_form)
        self.btn_clear.place(x=630, y=90, width=100, height=35)


        Label(self.frame, 
              text="Search:",
              bg="#1A0004",
              fg="#A0A0A0",
              font=("Segoe UI", 10, BOLD)).place(x=40, y=260)
        self.ent_search = Entry(self.frame,
                               bg="#3A1520",
                               fg="white", 
                               relief=FLAT, 
                               insertbackground="white", 
                               font=("Segoe UI", 11), 
                               highlightthickness=0)
        self.ent_search.place(x=100, y=258, width=250, height=30)
        self.ent_search.bind("<KeyRelease>", self.search_and_filter)

        Label(self.frame, 
              text="Filter:", 
              bg="#1A0004", 
              fg="#A0A0A0", 
              font=("Segoe UI", 10, BOLD)).place(x=380, y=260)
        self.combo_filter = ttk.Combobox(self.frame, 
                                         values=["All"] + self.blood_groups, 
                                         state="readonly", 
                                         font=("Segoe UI", 11), 
                                         style="TCombobox", 
                                         justify="center")
        self.combo_filter.set("All")
        self.combo_filter.place(x=430, y=258, width=100, height=30)
        self.combo_filter.bind("<<ComboboxSelected>>", self.search_and_filter)


        style.configure("Treeview", 
                        background="#2A0C16", 
                        foreground="white", 
                        fieldbackground="#2A0C16", 
                        rowheight=35, 
                        font=("Segoe UI", 10), 
                        borderwidth=0)
        
        style.configure("Treeview.Heading", 
                        background="#3A1520", 
                        foreground="#A0A0A0", 
                        font=("Segoe UI", 10, BOLD), 
                        relief=FLAT, 
                        borderwidth=0)
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])

        columns = ("ID", "Name", "Phone", "Blood Group", "City")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings")
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Phone", text="Phone")
        self.tree.heading("Blood Group", text="Blood Group")
        self.tree.heading("City", text="City")

        self.tree.column("ID", width=50, anchor=CENTER)
        self.tree.column("Name", width=200)
        self.tree.column("Phone", width=200)
        self.tree.column("Blood Group", width=150, anchor=CENTER)
        self.tree.column("City", width=200)

        self.tree.place(x=40, y=310, width=880, height=300)

    def add_donor(self):
        name = self.ent_name.get()
        phone = self.ent_phone.get()
        blood = self.combo_blood.get()
        city = self.ent_city.get()

        if name == "" or phone == "" or blood == "":
            return

        dummy_id = len(shared_data.donors_list) + 1
        new_donor = (dummy_id, name, phone, blood, city)
        
        shared_data.donors_list.append(new_donor)
        
        self.update_table(shared_data.donors_list)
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
            self.tree.insert("", END, values=donor)

    def search_and_filter(self, event=None):
        search_text = self.ent_search.get().lower()
        selected_group = self.combo_filter.get()

        filtered_results = []

        for donor in shared_data.donors_list:
            donor_name = donor[1].lower()
            donor_group = donor[3]

            name_matches = search_text in donor_name
            group_matches = (selected_group == "All") or (donor_group == selected_group)

            if name_matches and group_matches:
                filtered_results.append(donor)

        self.update_table(filtered_results)