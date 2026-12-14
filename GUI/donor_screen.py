from tkinter import *
from tkinter.font import BOLD
from tkinter import ttk
from tkinter import messagebox
from datetime import datetime
from database.db_manager import (
	add_donor as db_add_donor,
	search_donors,
	update_donor as db_update_donor,
	delete_donor as db_delete_donor,
	log_action,
	check_donor_eligibility,
)


class Donor_screen:
	def __init__(self, parent_frame, user_id=1, username="admin", role="Admin"):
		self.user_id = user_id
		self.username = username
		self.role = role

		self.frame = Frame(parent_frame, bg="#1A0004")
		self.frame.pack(fill=BOTH, expand=True)

		self.setup_ui()
		self.update_table(search_donors())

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

		self.btn_edit = Button(self.form_frame,
							   text="Edit Donor",
							   bg="#4A1D2A",
							   fg="white",
							   font=("Segoe UI", 10, BOLD),
							   relief=FLAT,
							   activebackground="#612536",
							   activeforeground="white",
							   cursor="hand2",
							   command=self.edit_donor)
		self.btn_edit.place(x=390, y=90, width=105, height=35)

		self.btn_delete = Button(self.form_frame,
								 text="Delete Donor",
								 bg="#7F1D1D",
								 fg="white",
								 font=("Segoe UI", 10, BOLD),
								 relief=FLAT,
								 activebackground="#991B1B",
								 activeforeground="white",
								 cursor="hand2",
								 command=self.delete_donor)
		self.btn_delete.place(x=510, y=90, width=105, height=35)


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

		Label(self.frame,
			  text="Tip: Double-click any donor to check 90-day eligibility",
			  bg="#1A0004",
			  fg="#F5C451",
			  font=("Segoe UI", 9, "italic")).place(x=560, y=263)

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
		self.tree.column("Name", width=200, anchor=CENTER)
		self.tree.column("Phone", width=200, anchor=CENTER)
		self.tree.column("Blood Group", width=150, anchor=CENTER)
		self.tree.column("City", width=200, anchor=CENTER)

		self.tree.place(x=40, y=310, width=880, height=300)
		self.tree.bind("<Double-1>", self.show_donor_eligibility)
		self.tree.bind("<<TreeviewSelect>>", self.fill_form_from_selection)

	def add_donor(self):
		name = self.ent_name.get()
		phone = self.ent_phone.get()
		blood = self.combo_blood.get()
		city = self.ent_city.get()

		if name == "" or phone == "" or blood == "":
			return
		existing = check_donor_eligibility(name, phone)
		if existing and existing["last_donation_date"]:
			last_date = datetime.strptime(existing["last_donation_date"], "%Y-%m-%d").date()
			days_passed = (datetime.now().date() - last_date).days
			if days_passed < 90:
				remaining = 90 - days_passed
				messagebox.showwarning(
					"Donor Not Eligible",
					f"{existing['full_name']} donated {days_passed} days ago ({existing['last_donation_date']}).\n"
					f"Must wait {remaining} more day(s) to complete 90 days."
				)
				return
			
		temp_nid = datetime.now().strftime("%Y%m%d%H%M%S")
		db_add_donor(name, temp_nid, "Unknown", "2000-01-01", 60.0, blood, phone, city, self.user_id)
		log_action(self.user_id, self.username, self.role, "Add Donor", f"Added donor {name} ({blood})")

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
			self.tree.insert(
				"",
				END,
				values=(
					donor["donor_id"],
					donor["full_name"],
					donor["phone"],
					donor["blood_type"],
					donor["city"],
				),
			)

	def search_and_filter(self, event=None):
		search_text = self.ent_search.get().strip()
		selected_group = self.combo_filter.get() or "All"

		filtered_results = search_donors(search_text, selected_group)
		self.update_table(filtered_results)
		
	def show_donor_eligibility(self, event=None):
		selected = self.tree.selection()
		if not selected:
			return
		values = self.tree.item(selected[0], "values")
		name, phone = values[1], values[2]
		donor = check_donor_eligibility(name, phone)

		if not donor or not donor["last_donation_date"]:
			messagebox.showinfo("Eligibility Status", f"{name}\nStatus: Eligible (No prior donation recorded).")
			return

		last_date = datetime.strptime(donor["last_donation_date"], "%Y-%m-%d").date()
		days_passed = (datetime.now().date() - last_date).days
		if days_passed < 90:
			messagebox.showwarning(
				"Eligibility Status",
				f"{name}\nLast Donation: {donor['last_donation_date']} ({days_passed} days ago)\n"
				f"Status: Not Eligible (Wait {90 - days_passed} more days)"
			)
		else:
			messagebox.showinfo(
				"Eligibility Status",
				f"{name}\nLast Donation: {donor['last_donation_date']} ({days_passed} days ago)\n"
				f"Status: Eligible to Donate!"
			)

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
		donor_id = int(values[0])
		name = values[1]
		phone = self.ent_phone.get().strip()
		city = self.ent_city.get().strip()

		if not phone or not city:
			messagebox.showwarning("Missing Info", "Phone and City cannot be empty.")
			return

		db_update_donor(donor_id, 60.0, phone, city)
		log_action(self.user_id, self.username, self.role, "Edit Donor", f"Updated donor {name} (ID: {donor_id})")
		self.update_table(search_donors())
		self.clear_form()
		messagebox.showinfo("Updated", f"Donor '{name}' updated successfully.")

	def delete_donor(self):
		selected = self.tree.selection()
		if not selected:
			messagebox.showwarning("No Selection", "Please select a donor from the table first.")
			return

		values = self.tree.item(selected[0], "values")
		donor_id = int(values[0])
		name = values[1]

		if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{name}'?"):
			return

		try:
			db_delete_donor(donor_id)
			log_action(self.user_id, self.username, self.role, "Delete Donor", f"Deleted donor {name} (ID: {donor_id})")
			self.update_table(search_donors())
			self.clear_form()
		except Exception:
			messagebox.showerror("Cannot Delete", f"'{name}' has linked donation records and cannot be deleted.")	