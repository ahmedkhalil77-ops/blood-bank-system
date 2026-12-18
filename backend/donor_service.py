import sqlite3
import uuid
from datetime import date, datetime
from database import queries
from backend.audit_service import log_action

MIN_DAYS_BETWEEN_DONATIONS = 90

def search_donors(keyword="", blood_type="All"):
    return queries.search_donors(keyword.strip(), blood_type)

def register_donor(name, phone, blood_type, city, user_id, username, role):
    """Add a donor. Raises ValueError with a user-friendly message if it can't."""
    name, phone, city = name.strip(), phone.strip(), city.strip()
    if not name or not phone or not blood_type:
        raise ValueError("Name, phone and blood group are required.")

    existing = queries.find_donor_by_phone(phone)
    if existing:
        raise ValueError(
            f"{existing['full_name']} is already registered with this phone number.\n"
            "Double-click the donor in the table to check eligibility."
        )

    queries.add_donor(name, f"TMP-{uuid.uuid4().hex[:12]}", "Unknown", "2000-01-01", 60.0,
                      blood_type, phone, city, user_id)
    log_action(user_id, username, role, "Add Donor", f"Added donor {name} ({blood_type})")


def update_donor_contact(donor_id, phone, city, user_id, username, role):
    phone, city = phone.strip(), city.strip()
    if not phone or not city:
        raise ValueError("Phone and City cannot be empty.")
    donor = queries.get_donor(donor_id)
    if donor is None:
        raise ValueError("Donor not found.")
    queries.update_donor(donor_id, phone, city)
    log_action(user_id, username, role, "Edit Donor", f"Updated donor {donor['full_name']} (ID: {donor_id})")


def remove_donor(donor_id, user_id, username, role):
    donor = queries.get_donor(donor_id)
    if donor is None:
        raise ValueError("Donor not found.")
    try:
        queries.delete_donor(donor_id)
    except sqlite3.IntegrityError:
        raise ValueError(f"'{donor['full_name']}' has linked donation records and cannot be deleted.")
    log_action(user_id, username, role, "Delete Donor", f"Deleted donor {donor['full_name']} (ID: {donor_id})")


def get_eligibility(donor_id):
    """90-day rule. Returns None if the donor doesn't exist, otherwise a dict:
    name, eligible, last_donation_date, days_since, days_remaining."""
    donor = queries.get_donor(donor_id)
    if donor is None:
        return None
    last = donor["last_donation_date"]
    if not last:
        return {"name": donor["full_name"], "eligible": True, "last_donation_date": None,
                "days_since": None, "days_remaining": 0}

    days_since = (date.today() - datetime.strptime(last, "%Y-%m-%d").date()).days
    days_remaining = max(0, MIN_DAYS_BETWEEN_DONATIONS - days_since)
    return {"name": donor["full_name"], "eligible": days_remaining == 0, "last_donation_date": last,
            "days_since": days_since, "days_remaining": days_remaining}