from datetime import date, datetime
from backend.inventory_service import get_blood_units

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

def get_stock_summary():
    """Return (summary, totals).
    summary = {group: {"Available": n, "Issued": n, "Expired": n, "Total": n}}
    totals  = the same four keys summed over all groups."""
    summary = {g: {"Available": 0, "Issued": 0, "Expired": 0, "Total": 0} for g in BLOOD_GROUPS}
    for unit in get_blood_units(status="All"):
        row = summary.get(unit["blood_type"])
        if row is None:
            continue
        if unit["status"] in row:
            row[unit["status"]] += 1
        row["Total"] += 1

    totals = {key: sum(row[key] for row in summary.values())
              for key in ("Available", "Issued", "Expired", "Total")}
    return summary, totals


def get_attention_units(days=7):
    """Available units that are already past expiry or expire within `days` days.
    Each unit dict gets an extra "label": "Expired" or "Expiring soon"."""
    today = date.today()
    result = []
    for unit in get_blood_units(status="Available"):
        try:
            expiry = datetime.strptime(unit["expiry_date"], "%Y-%m-%d").date()
        except (ValueError, TypeError):
            continue
        days_left = (expiry - today).days
        if days_left < 0:
            label = "Expired"
        elif days_left <= days:
            label = "Expiring soon"
        else:
            continue
        result.append({**unit, "label": label})
    return result