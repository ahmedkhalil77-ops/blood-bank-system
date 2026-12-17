import os
import secrets
import sqlite3
import hashlib
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bb.db")
PBKDF2_ITERATIONS = 200_000


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def hash_password(password: str) -> str:
    """Return "salt$hash" using PBKDF2-HMAC-SHA256 with a random salt."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), PBKDF2_ITERATIONS)
    return f"{salt}${digest.hex()}"


def check_password(password: str, stored: str) -> bool:
    """Compare a plain password with a stored "salt$hash" value."""
    if "$" not in stored:
        return False
    salt, expected = stored.split("$", 1)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), PBKDF2_ITERATIONS)
    return secrets.compare_digest(digest.hex(), expected)


def days_ago(n: int) -> str:
    return (datetime.now() - timedelta(days=n)).strftime("%Y-%m-%d")


def days_ahead(n: int) -> str:
    return (datetime.now() + timedelta(days=n)).strftime("%Y-%m-%d")

def create_tables():
    with get_connection() as conn:
        
        # Nursing
        conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )
        """)



        # Hospitals
        conn.execute("""
        CREATE TABLE IF NOT EXISTS hospitals (
            hospital_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL,
            phone TEXT,
            contact_person TEXT
        )
        """)

        # Donors
        conn.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            national_id TEXT NOT NULL UNIQUE,
            gender TEXT NOT NULL,
            birth_date TEXT NOT NULL,
            weight_kg REAL NOT NULL,
            blood_type TEXT NOT NULL,
            phone TEXT,
            city TEXT,
            last_donation_date TEXT,
            registered_by INTEGER NOT NULL,
            FOREIGN KEY (registered_by) REFERENCES users(user_id)
        )
        """)

        # Donations
        conn.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_id INTEGER NOT NULL,
            donation_date TEXT NOT NULL,
            volume_ml INTEGER NOT NULL,
            hemoglobin_level REAL,
            screening_result TEXT NOT NULL,
            recorded_by INTEGER NOT NULL,
            FOREIGN KEY (donor_id) REFERENCES donors(donor_id),
            FOREIGN KEY (recorded_by) REFERENCES users(user_id)
        )
        """)

        #  Blood_units 
        conn.execute("""
        CREATE TABLE IF NOT EXISTS blood_units (
            unit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            donation_id INTEGER NOT NULL,
            blood_type TEXT NOT NULL,
            component TEXT NOT NULL,
            collected_date TEXT NOT NULL,
            expiry_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (donation_id) REFERENCES donations(donation_id)
        )
        """)

        #  Blood_request 
        conn.execute("""
        CREATE TABLE IF NOT EXISTS blood_requests (
            request_id INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_id INTEGER NOT NULL,
            patient_name TEXT NOT NULL,
            blood_type TEXT NOT NULL,
            component TEXT NOT NULL,
            units_needed INTEGER NOT NULL,
            urgency TEXT NOT NULL,
            status TEXT NOT NULL,
            request_date TEXT NOT NULL,
            created_by INTEGER NOT NULL,
            FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id),
            FOREIGN KEY (created_by) REFERENCES users(user_id)
        )
        """)

        # Allocate blood units to requests
        conn.execute("""
        CREATE TABLE IF NOT EXISTS request_allocations (
            allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id INTEGER NOT NULL,
            unit_id INTEGER NOT NULL UNIQUE,
            issued_date TEXT NOT NULL,
            issued_by INTEGER NOT NULL,
            FOREIGN KEY (request_id) REFERENCES blood_requests(request_id),
            FOREIGN KEY (unit_id) REFERENCES blood_units(unit_id),
            FOREIGN KEY (issued_by) REFERENCES users(user_id)
        )
        """)
    # سجل النشاط (History / Audit Logs)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT NOT NULL,
            role TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            created_at TEXT NOT NULL
        )
        """)

        # منع حذف أو تعديل سجل النشاط حتى من داخل SQLite
        conn.execute("""
        CREATE TRIGGER IF NOT EXISTS prevent_audit_delete
        BEFORE DELETE ON audit_logs
        BEGIN
            SELECT RAISE(ABORT, 'Audit logs cannot be deleted');
        END;
        """)
        conn.execute("""
        CREATE TRIGGER IF NOT EXISTS prevent_audit_update
        BEFORE UPDATE ON audit_logs
        BEGIN
            SELECT RAISE(ABORT, 'Audit logs cannot be modified');
        END;
        """)


        ###########################################################################
        ###########################################################################
        ################                SEED DATA                 ###################


def seed_data():
    with get_connection() as conn:
# Ensure the database is empty to prevent duplicate data on restart
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            return
  # 1. Users 
        users_data = [
            ("admin", hash_password("admin123"), "Ahmed Khalil", "Admin", 1, "2026-11-01"),
            ("staff1", hash_password("staff123"), "Ahmed Wael", "Staff", 1, "2026-11-01"),
        ]
        conn.executemany("""
            INSERT INTO users (username, password_hash, full_name, role, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, users_data)
 # 2. Hospitals
        hospitals_data = [
            ("Benha University Hospital", "Benha", "0502200111", "Dr.Ahmed Elsaey"),
            ("Cairo General Hospital", "Cairo", "0223456789", "Dr.Mohamed Khafaga"),
            ("Alexandria Medical Center", "Alexandria", "034567890", "Dr. Randa Sameh"),
        ]
        conn.executemany("""
            INSERT INTO hospitals (name, city, phone, contact_person)
            VALUES (?, ?, ?, ?)
        """, hospitals_data)

# 3. Donors (covering all 8 blood types with weight)
        donors_data = [
            ("Mostafa Wael", "29901011200111", "Male", "1999-01-01", 75.5, "O+", "01011112222", "Mansoura", "2026-11-10", 1),
            ("Mohamed Shehab", "30105151200222", "Male", "2001-05-15", 62.0, "A+", "01022223333", "Talkha", "2026-11-12", 2),
            ("Elsaied Mahmoud", "29803201200333", "Male", "1998-03-20", 82.0, "B+", "01133334444", "Cairo", "2026-11-15", 2),
            ("Abdelnaser Khalil", "30207101200444", "Male", "2002-07-10", 58.5, "O-", "01244445555", "Mansoura", "2026-10-18", 1),
            ("Ziad Houssam", "29511051200555", "Male", "1995-11-05", 79.0, "AB+", "01555556666", "Alexandria", "2026-11-18", 2),
            ("Samira Mousa", "30009221200666", "Female", "2000-09-22", 64.0, "A-", "01066667777", "Mansoura", "2026-10-01", 1),
            ("Khalid Noser", "29704121200777", "Male", "1997-04-12", 71.0, "B-", "01177778888", "Cairo", "2026-11-19", 2),
            ("Mortada Mansour", "30302181200888", "Male", "2003-02-18", 55.0, "AB-", "01288889999", "Talkha", "2026-11-20", 1),
        ]
        conn.executemany("""
            INSERT INTO donors (full_name, national_id, gender, birth_date, weight_kg, blood_type, phone, city, last_donation_date, registered_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, donors_data)

# 4. Donations (7 passed + 1 rejected for lab screening test)
        donations_data = [
            (1, "2026-11-10", 450, 14.2, "Passed", 2),
            (2, "2026-11-12", 450, 12.8, "Passed", 2),
            (3, "2026-11-15", 450, 15.0, "Passed", 1),
            (4, "2026-10-18", 450, 13.1, "Passed", 2),
            (5, "2026-11-18", 450, 14.5, "Passed", 2),
            (6, "2026-10-01", 450, 13.0, "Passed", 1),
            (7, "2026-11-19", 450, 14.8, "Passed", 2),
            (8, "2026-11-20", 450, 10.9, "Failed", 2),
        ]
        conn.executemany("""
            INSERT INTO donations (donor_id, donation_date, volume_ml, hemoglobin_level, screening_result, recorded_by)
            VALUES (?, ?, ?, ?, ?, ?)
        """, donations_data)

# 5. Blood units (some expiring soon, some available, and some issued/expired)
        blood_units_data = [
            (1, "O+", "Whole Blood", "2026-11-10", "2026-12-15", "Available"),
            (1, "O+", "Plasma", "2026-11-10", "2026-11-28", "Available"),      # قريب الانتهاء
            (2, "A+", "Red Cells", "2026-11-12", "2026-12-17", "Available"),
            (3, "B+", "Platelets", "2026-11-15", "2026-11-27", "Available"),   # قريب الانتهاء
            (4, "O-", "Whole Blood", "2026-10-18", "2026-11-29", "Available"), # قريب الانتهاء
            (5, "AB+", "Red Cells", "2026-11-18", "2026-12-23", "Available"),
            (6, "A-", "Whole Blood", "2026-10-01", "2026-11-05", "Expired"),   # منتهي الصلاحية
            (7, "B-", "Red Cells", "2026-11-19", "2026-12-24", "Issued"),      # مصروف لطلب رقم 1
        ]
        conn.executemany("""
            INSERT INTO blood_units (donation_id, blood_type, component, collected_date, expiry_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, blood_units_data)

# 6. Hospital requests
        requests_data = [
            (1, "Hassan Ali", "B-", "Red Cells", 1, "Urgent", "Fulfilled", "2026-11-20", 2),
            (2, "Mona Fathy", "O-", "Whole Blood", 1, "Emergency", "Pending", "2026-11-24", 1),
            (3, "Ali Gamal", "A+", "Red Cells", 2, "Normal", "Pending", "2026-11-24", 2),
        ]
        conn.executemany("""
            INSERT INTO blood_requests (hospital_id, patient_name, blood_type, component, units_needed, urgency, status, request_date, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, requests_data)

# 7. Allocate and issue unit #8 to request #1
        conn.execute("""
            INSERT INTO request_allocations (request_id, unit_id, issued_date, issued_by)
            VALUES (?, ?, ?, ?)
        """, (1, 8, "2026-11-21", 2))



        #########################################################################
        #########################################################################




# ==================== 1. Users & Auth ====================
def verify_login(username: str, password: str):
    with get_connection() as conn:
        user = conn.execute(
            "SELECT user_id, username, full_name, role, password_hash "
            "FROM users WHERE username = ? AND is_active = 1",
            (username,)
        ).fetchone()
    if user and check_password(password, user["password_hash"]):
        return {key: user[key] for key in ("user_id", "username", "full_name", "role")}
    return None

# ==================== 2. Donors (CRUD) ====================
def add_donor(full_name, national_id, gender, birth_date, weight_kg, blood_type, phone, city, registered_by):
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO donors (full_name, national_id, gender, birth_date, weight_kg, blood_type, phone, city, registered_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (full_name, national_id, gender, birth_date, weight_kg, blood_type, phone, city, registered_by))
        return cur.lastrowid


def search_donors(keyword="", blood_type="All"):
    query = "SELECT * FROM donors WHERE (full_name LIKE ? OR national_id LIKE ?)"
    params = [f"%{keyword}%", f"%{keyword}%"]
    if blood_type != "All":
        query += " AND blood_type = ?"
        params.append(blood_type)
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def update_donor(donor_id, phone, city):
    with get_connection() as conn:
        conn.execute(
            "UPDATE donors SET phone = ?, city = ? WHERE donor_id = ?",
            (phone, city, donor_id)
        )


def delete_donor(donor_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM donors WHERE donor_id = ?", (donor_id,))

def check_donor_eligibility(name, phone):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT full_name, last_donation_date FROM donors WHERE phone = ?",
            (phone.strip(),)
        ).fetchone()
        return dict(row) if row else None


# ==================== 3. Donations & Blood Units ====================
def record_donation_and_unit(donor_id, volume_ml, hemoglobin, screening_result, blood_type, component, collected_date, expiry_date, staff_id):
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO donations (donor_id, donation_date, volume_ml, hemoglobin_level, screening_result, recorded_by)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (donor_id, collected_date, volume_ml, hemoglobin, screening_result, staff_id))
        donation_id = cur.lastrowid

        conn.execute("UPDATE donors SET last_donation_date = ? WHERE donor_id = ?", (collected_date, donor_id))

        if screening_result == "Passed":
            conn.execute("""
                INSERT INTO blood_units (donation_id, blood_type, component, collected_date, expiry_date, status)
                VALUES (?, ?, ?, ?, ?, 'Available')
            """, (donation_id, blood_type, component, collected_date, expiry_date))
        return donation_id


def get_blood_units(blood_type="All", status="Available"):
    query = "SELECT * FROM blood_units WHERE 1=1"
    params = []
    if blood_type != "All":
        query += " AND blood_type = ?"
        params.append(blood_type)
    if status != "All":
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY expiry_date ASC"
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def update_unit_status(unit_id, new_status):
    with get_connection() as conn:
        conn.execute("UPDATE blood_units SET status = ? WHERE unit_id = ?", (new_status, unit_id))


# ==================== 4. Hospitals & Blood Requests ====================
def get_hospitals():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM hospitals ORDER BY name ASC").fetchall()]


def create_request(hospital_id, patient_name, blood_type, component, units_needed, urgency, created_by):
    today = datetime.now().strftime("%Y-%m-%d")
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO blood_requests (hospital_id, patient_name, blood_type, component, units_needed, urgency, status, request_date, created_by)
            VALUES (?, ?, ?, ?, ?, ?, 'Pending', ?, ?)
        """, (hospital_id, patient_name, blood_type, component, units_needed, urgency, today, created_by))
        return cur.lastrowid


def get_requests(status="All"):
    query = """
        SELECT br.*, h.name AS hospital_name
        FROM blood_requests br
        JOIN hospitals h ON br.hospital_id = h.hospital_id
    """
    params = []
    if status != "All":
        query += " WHERE br.status = ?"
        params.append(status)
    query += " ORDER BY br.request_date DESC"
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def allocate_unit_to_request(request_id, unit_id, issued_by):
    today = datetime.now().strftime("%Y-%m-%d")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO request_allocations (request_id, unit_id, issued_date, issued_by) VALUES (?, ?, ?, ?)",
            (request_id, unit_id, today, issued_by)
        )
        conn.execute("UPDATE blood_units SET status = 'Issued' WHERE unit_id = ?", (unit_id,))

        req = conn.execute("SELECT units_needed FROM blood_requests WHERE request_id = ?", (request_id,)).fetchone()
        allocated = conn.execute("SELECT COUNT(*) FROM request_allocations WHERE request_id = ?", (request_id,)).fetchone()[0]
        new_status = "Fulfilled" if req and allocated >= req["units_needed"] else "Partial"
        conn.execute("UPDATE blood_requests SET status = ? WHERE request_id = ?", (new_status, request_id))


# ==================== 5. Reports & Statistics ====================
def report_stock_by_blood_type():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("""
            SELECT blood_type, COUNT(*) AS total_units
            FROM blood_units
            WHERE status = 'Available'
            GROUP BY blood_type
            ORDER BY total_units DESC
        """).fetchall()]


def report_expiring_soon(days=7):
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("""
            SELECT unit_id, blood_type, component, expiry_date
            FROM blood_units
            WHERE status = 'Available'
              AND date(expiry_date) <= date('now', '+' || ? || ' days')
            ORDER BY expiry_date ASC
        """, (days,)).fetchall()]

# ==================== 6. Audit Logs (History) ====================
def log_action(user_id, username, role, action, details=""):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO audit_logs (user_id, username, role, action, details, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, username, role, action, details, now))


def get_audit_logs(keyword=""):
    query = "SELECT * FROM audit_logs"
    params = []
    if keyword:
        query += " WHERE username LIKE ? OR action LIKE ? OR details LIKE ?"
        like = f"%{keyword}%"
        params = [like, like, like]
    query += " ORDER BY log_id DESC"
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


if __name__ == "__main__":
    create_tables()
    seed_data()
    print("Database & Seed Data Ready!")
     