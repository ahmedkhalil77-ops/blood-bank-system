from datetime import datetime, timedelta
from database.connection import get_connection

def days_ago(n: int) -> str:
    return (datetime.now() - timedelta(days=n)).strftime("%Y-%m-%d")

def days_ahead(n: int) -> str:
    return (datetime.now() + timedelta(days=n)).strftime("%Y-%m-%d")

def seed_data(hash_password):
    """Fill an empty database with demo data.
    `hash_password` is passed in (from backend.security) so the database
    layer never has to import the backend. All dates are relative to today,
    so the demo data never goes stale.
    """
    with get_connection() as conn:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            return

        conn.executemany("""
            INSERT INTO users (username, password_hash, full_name, role, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            ("admin", hash_password("admin123"), "Ahmed Khalil", "Admin", 1, days_ago(30)),
            ("staff", hash_password("staff123"), "Ahmed Wael", "Staff", 1, days_ago(30)),
        ])

        conn.executemany("""
            INSERT INTO hospitals (name, city, phone, contact_person)
            VALUES (?, ?, ?, ?)
        """, [
            ("Benha University Hospital", "Benha", "0502200111", "Dr.Ahmed Elsaey"),
            ("Cairo General Hospital", "Cairo", "0223456789", "Dr.Mohamed Khafaga"),
            ("Alexandria Medical Center", "Alexandria", "034567890", "Dr. Randa Sameh"),
        ])

        conn.executemany("""
            INSERT INTO donors (full_name, national_id, gender, birth_date, weight_kg, blood_type,
                                phone, city, last_donation_date, registered_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            ("Mostafa Wael", "29901011200111", "Male", "1999-01-01", 75.5, "O+", "01011112222", "Mansoura", days_ago(14), 1),
            ("Mohamed Shehab", "30105151200222", "Male", "2001-05-15", 62.0, "A+", "01022223333", "Talkha", days_ago(12), 2),
            ("Elsaied Mahmoud", "29803201200333", "Male", "1998-03-20", 82.0, "B+", "01133334444", "Cairo", days_ago(9), 2),
            ("Abdelnaser Khalil", "30207101200444", "Male", "2002-07-10", 58.5, "O-", "01244445555", "Mansoura", days_ago(37), 1),
            ("Ziad Houssam", "29511051200555", "Male", "1995-11-05", 79.0, "AB+", "01555556666", "Alexandria", days_ago(6), 2),
            ("Samira Mousa", "30009221200666", "Female", "2000-09-22", 64.0, "A-", "01066667777", "Mansoura", days_ago(100), 1),
            ("Khalid Noser", "29704121200777", "Male", "1997-04-12", 71.0, "B-", "01177778888", "Cairo", days_ago(5), 2),
            ("Mortada Mansour", "30302181200888", "Male", "2003-02-18", 55.0, "AB-", "01288889999", "Talkha", days_ago(4), 1),
        ])

        conn.executemany("""
            INSERT INTO donations (donor_id, donation_date, volume_ml, hemoglobin_level, screening_result, recorded_by)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, days_ago(14), 450, 14.2, "Passed", 2),
            (2, days_ago(12), 450, 12.8, "Passed", 2),
            (3, days_ago(9), 450, 15.0, "Passed", 1),
            (4, days_ago(37), 450, 13.1, "Passed", 2),
            (5, days_ago(6), 450, 14.5, "Passed", 2),
            (6, days_ago(100), 450, 13.0, "Passed", 1),
            (7, days_ago(5), 450, 14.8, "Passed", 2),
            (8, days_ago(4), 450, 10.9, "Failed", 2),
        ])

        conn.executemany("""
            INSERT INTO blood_units (donation_id, blood_type, component, collected_date, expiry_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "O+", "Whole Blood", days_ago(14), days_ahead(21), "Available"),
            (1, "O+", "Plasma", days_ago(14), days_ahead(4), "Available"),       
            (2, "A+", "Red Cells", days_ago(12), days_ahead(23), "Available"),
            (3, "B+", "Platelets", days_ago(9), days_ahead(3), "Available"),     
            (4, "O-", "Whole Blood", days_ago(37), days_ahead(5), "Available"),  
            (5, "AB+", "Red Cells", days_ago(6), days_ahead(29), "Available"),
            (6, "A-", "Whole Blood", days_ago(100), days_ago(65), "Expired"),   
            (7, "B-", "Red Cells", days_ago(5), days_ahead(30), "Issued"),       
        ])


        conn.executemany("""
            INSERT INTO blood_requests (hospital_id, patient_name, blood_type, component, units_needed,
                                        urgency, status, request_date, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (1, "Hassan Ali", "B-", "Red Cells", 1, "Urgent", "Fulfilled", days_ago(4), 2),
            (2, "Mona Fathy", "O-", "Whole Blood", 1, "Emergency", "Pending", days_ago(0), 1),
            (3, "Ali Gamal", "A+", "Red Cells", 2, "Normal", "Pending", days_ago(0), 2),
        ])

        conn.execute("""
            INSERT INTO request_allocations (request_id, unit_id, issued_date, issued_by)
            VALUES (?, ?, ?, ?)
        """, (1, 8, days_ago(3), 2))
