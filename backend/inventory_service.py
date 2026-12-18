from datetime import date
from database import queries

def get_blood_units(blood_type="All", status="Available"):
    return queries.get_blood_units(blood_type, status)

def expire_old_units():
    """Flip 'Available' units that are past their expiry date to 'Expired'."""
    return queries.expire_old_units(date.today().isoformat())