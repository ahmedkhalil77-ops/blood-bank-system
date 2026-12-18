"""All SQL lives here. No business rules, no GUI code."""
from datetime import datetime

from database.connection import get_connection


def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


# Users 
def get_user_by_username(username):
    """Return the active user (including password_hash) or None."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT user_id, username, full_name, role, password_hash "
            "FROM users WHERE username = ? AND is_active = 1",
            (username,),
        ).fetchone()
    return dict(row) if row else None


#Donors 
def add_donor(full_name, national_id, gender, birth_date, weight_kg, blood_type, phone, city, registered_by):
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO donors (full_name, national_id, gender, birth_date, weight_kg, blood_type, phone, city, registered_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (full_name, national_id, gender, birth_date, weight_kg, blood_type, phone, city, registered_by))
        return cur.lastrowid


def get_donor(donor_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM donors WHERE donor_id = ?", (donor_id,)).fetchone()
    return dict(row) if row else None


def find_donor_by_phone(phone):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM donors WHERE phone = ?", (phone,)).fetchone()
    return dict(row) if row else None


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
        conn.execute("UPDATE donors SET phone = ?, city = ? WHERE donor_id = ?", (phone, city, donor_id))


def delete_donor(donor_id):
    """Raises sqlite3.IntegrityError if the donor still has donations."""
    with get_connection() as conn:
        conn.execute("DELETE FROM donors WHERE donor_id = ?", (donor_id,))


# Donations And Blood units
def record_donation_and_unit(donor_id, volume_ml, hemoglobin, screening_result, blood_type,
                             component, collected_date, expiry_date, staff_id):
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


def expire_old_units(today):
    """Mark every 'Available' unit whose expiry date has passed as 'Expired'."""
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE blood_units SET status = 'Expired' WHERE status = 'Available' AND expiry_date < ?",
            (today,),
        )
        return cur.rowcount


#Hospitals And Requests
def get_hospitals():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM hospitals ORDER BY name ASC").fetchall()]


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


def create_request_and_issue(hospital_id, patient_name, blood_type, component, units_needed,
                             urgency, unit_ids, user_id):
    """Create a request and issue the given units to it in ONE transaction.

    Either everything is saved or nothing is. A unit that is no longer
    'Available' aborts (and rolls back) the whole operation.
    """
    today = _today()
    status = "Fulfilled" if len(unit_ids) >= units_needed else "Partially Fulfilled"
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO blood_requests (hospital_id, patient_name, blood_type, component, units_needed,
                                        urgency, status, request_date, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (hospital_id, patient_name, blood_type, component, units_needed, urgency, status, today, user_id))
        request_id = cur.lastrowid

        for unit_id in unit_ids:
            changed = conn.execute(
                "UPDATE blood_units SET status = 'Issued' WHERE unit_id = ? AND status = 'Available'",
                (unit_id,),
            ).rowcount
            if changed == 0:
                raise ValueError(f"Unit {unit_id} is no longer available.")
            conn.execute(
                "INSERT INTO request_allocations (request_id, unit_id, issued_date, issued_by) VALUES (?, ?, ?, ?)",
                (request_id, unit_id, today, user_id),
            )
        return request_id


#Audit logs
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
