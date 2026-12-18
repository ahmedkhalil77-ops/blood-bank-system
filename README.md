# Blood Sync — Blood Bank Management System

A desktop Blood Bank Management System built with **Python (Tkinter)**, **SQLite**, and a **C++ Data Structures Engine** (`unordered_map` + `priority_queue` Min-Heap) to manage donors, blood inventory, hospital requests, and FEFO (First-Expired, First-Out) unit allocation.

## Key Features
- **Role-Based Authentication:** Separate access levels for `Admin` (full access + Audit History) and `Staff` (operations). Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes.
- **Donor Management & 90-Day Eligibility:** Register, search, filter, edit, and delete donors, with automatic 90-day donation interval verification (double-click any donor to check status). Duplicate phone numbers are rejected, and donors with donation records cannot be deleted.
- **Inventory Tracking:** Monitor blood units by group and status (`Available`, `Issued`, `Expired`) with color-coded expiry alerts (within 7 days / expired). Units past their expiry date are marked `Expired` automatically at startup.
- **Smart C++ Matching Engine:** Uses a Hash Map for blood-type compatibility rules and a Min-Heap to automatically allocate the earliest-expiring compatible blood unit.
- **Safe Blood Issuance:** A request and all of its allocated units are saved in a single database transaction, so a failure never leaves half-issued blood. Requests are marked `Fulfilled` or `Partially Fulfilled`.
- **Reports & Statistics:** Live overview of total, available, issued, and attention-needed units, plus stock breakdown by blood group and expiring-soon alerts.
- **Immutable Audit Logs (Admin Only):** Tracks login, logout, donor changes, and blood issuance in `audit_logs`, protected by SQLite triggers against deletion or modification.

## Tech Stack
- **GUI:** Python 3.9+, Tkinter (`ttk`)
- **Backend:** Python service modules (business rules, validation, auditing)
- **Database:** SQLite (`database/bb.db`)
- **Engine:** C++ (`cpp_engine/ds_engine.cpp` -> `ds_engine.exe`)
- **Bridge:** Python `subprocess` (`backend/cpp_bridge.py`)

## Architecture
The code is split into three layers. Each layer only talks to the one below it:

```text
gui  ->  backend  ->  database
              \->  cpp_engine (via backend/cpp_bridge.py)
```

- **`gui/`** only draws screens and reacts to clicks. It contains no SQL and no business rules.
- **`backend/`** holds the rules (90-day eligibility, stock matching, login checks, audit logging, reports).
- **`database/`** holds the SQLite connection, schema, demo data, and every SQL query.

## Project Structure
```text
blood-bank-system/
├── main.py                    # Application entry point
├── gui/                       # Presentation layer (Tkinter screens)
│   ├── login.py
│   ├── dashboard.py
│   ├── donor_screen.py
│   ├── inventory_screen.py
│   ├── requests_screen.py
│   ├── reports_screen.py
│   └── history_screen.py
├── backend/                   # Business logic layer
│   ├── startup.py             # Creates tables, seeds data, expires old units
│   ├── security.py            # Password hashing and checking
│   ├── auth_service.py        # Login
│   ├── audit_service.py       # Audit log
│   ├── donor_service.py       # Donor rules + 90-day eligibility
│   ├── inventory_service.py   # Stock queries + expiry update
│   ├── request_service.py     # Hospital requests + blood issuance
│   ├── report_service.py      # Report calculations
│   └── cpp_bridge.py          # Connects Python with the C++ engine
├── database/                  # Data layer
│   ├── connection.py          # SQLite connection helper
│   ├── schema.py              # Tables and audit-log triggers
│   ├── seed.py                # Demo data (dates relative to today)
│   ├── queries.py             # All SQL queries
│   └── bb.db                  # Auto-generated SQLite database
├── cpp_engine/
│   ├── ds_engine.cpp          # C++ compatibility & Min-Heap FEFO engine
│   └── ds_engine.exe          # Compiled C++ executable (Windows)
└── docs/                      # ERD, schema, and project proposal
```

## How to Run
1. Make sure **Python 3.9+** is installed on your machine.
2. Clone the repository and open a terminal in the project folder (the one containing `main.py`):
   ```bash
   python main.py
   ```
   On the first run, the database is created automatically with demo data.
3. *(Optional)* To recompile the C++ engine using MinGW `g++`:
   ```bash
   g++ -static cpp_engine/ds_engine.cpp -o cpp_engine/ds_engine.exe
   ```
   The included `ds_engine.exe` is a Windows build. On other systems, recompile it from the `.cpp` file first.

To reset the demo data, close the app, delete `database/bb.db`, and run it again.

## Default Test Accounts
| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` |
| **Staff** | `staff` | `staff123` |

Choose the matching role with the **Sign in as** toggle on the login screen. Change these passwords before using the system outside of testing.