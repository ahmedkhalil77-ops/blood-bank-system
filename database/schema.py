from database.connection import get_connection

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hospitals (
    hospital_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL,
    phone TEXT,
    contact_person TEXT
);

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
);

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
);

CREATE TABLE IF NOT EXISTS blood_units (
    unit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    donation_id INTEGER NOT NULL,
    blood_type TEXT NOT NULL,
    component TEXT NOT NULL,
    collected_date TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (donation_id) REFERENCES donations(donation_id)
);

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
);

CREATE TABLE IF NOT EXISTS request_allocations (
    allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL,
    unit_id INTEGER NOT NULL UNIQUE,
    issued_date TEXT NOT NULL,
    issued_by INTEGER NOT NULL,
    FOREIGN KEY (request_id) REFERENCES blood_requests(request_id),
    FOREIGN KEY (unit_id) REFERENCES blood_units(unit_id),
    FOREIGN KEY (issued_by) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT NOT NULL,
    role TEXT NOT NULL,
    action TEXT NOT NULL,
    details TEXT,
    created_at TEXT NOT NULL
);

CREATE TRIGGER IF NOT EXISTS prevent_audit_delete
BEFORE DELETE ON audit_logs
BEGIN
    SELECT RAISE(ABORT, 'Audit logs cannot be deleted');
END;

CREATE TRIGGER IF NOT EXISTS prevent_audit_update
BEFORE UPDATE ON audit_logs
BEGIN
    SELECT RAISE(ABORT, 'Audit logs cannot be modified');
END;
"""


def create_tables():
    with get_connection() as conn:
        conn.executescript(SCHEMA)
