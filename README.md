# Blood Sync — Blood Bank Management System

A desktop Blood Bank Management System built with **Python (Tkinter)**, **SQLite**, and a **C++ Data Structures Engine** (`unordered_map` + `priority_queue` Min-Heap) to manage donors, blood inventory, hospital requests, and FEFO (First-Expired, First-Out) unit allocation.

## Key Features
- **Role-Based Authentication:** Separate access levels for `Admin` (full access + Audit History) and `Staff` (operations), with SHA-256 password hashing.
- **Donor Management & 90-Day Eligibility:** Register, search, filter, edit, and delete donors, with automatic 90-day donation interval verification (double-click any donor to check status).
- **Inventory Tracking:** Monitor blood units by group and status (`Available`, `Issued`, `Expired`) with color-coded expiry alerts (within 7 days / expired).
- **Smart C++ Matching Engine:** Uses a Hash Map for blood-type compatibility rules and a Min-Heap to automatically allocate the earliest-expiring compatible blood unit.
- **Reports & Statistics:** Live overview of total, available, issued, and attention-needed units, plus stock breakdown by blood group and expiring-soon alerts.
- **Immutable Audit Logs (Admin Only):** Tracks login, logout, donor updates, and blood issuance in `audit_logs` protected by SQLite triggers against deletion or modification.

## Tech Stack
- **GUI:** Python 3, Tkinter (`ttk`)
- **Database:** SQLite (`database/bb.db`)
- **Core Engine:** C++ (`cpp_engine/ds_engine.cpp` -> `ds_engine.exe`)
- **Bridge:** Python `subprocess` (`core/cpp_bridge.py`)

## Project Structure
```text
blood-bank-system/
├── main.py                  # Application entry point
├── core/
│   └── cpp_bridge.py        # Connects Python GUI/DB with C++ engine
├── cpp_engine/
│   ├── ds_engine.cpp        # C++ compatibility & Min-Heap FEFO engine
│   └── ds_engine.exe        # Compiled C++ executable
├── database/
│   ├── db_manager.py        # SQLite schema, triggers, seed data & queries
│   └── bb.db                # Auto-generated SQLite database
└── GUI/
    ├── login.py
    ├── dashboard.py
    ├── donor_screen.py
    ├── Inventory_screen.py
    ├── Requests_screen.py
    ├── Reports_screen.py
    └── History_screen.py


    ## How to Run
1. Make sure **Python 3** is installed on your machine.
2. Clone the repository and open a terminal in the project folder:
   ```bash
   python main.py
   ```
3. *(Optional)* To recompile the C++ engine using MinGW `g++`:
   ```bash
   g++ -static cpp_engine/ds_engine.cpp -o cpp_engine/ds_engine.exe
   ```

## Default Test Accounts
| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` |
| **Staff** | `staff1` | `staff123` |