from datetime import date
from database import queries
from backend.audit_service import log_action
from backend.cpp_bridge import COMPATIBLE_DONORS, find_best_compatible_unit

def get_hospitals():
    return queries.get_hospitals()

def get_compatible_donor_types(blood_group):
    return COMPATIBLE_DONORS.get(blood_group, [])

def issue_blood(hospital_id, hospital_name, blood_group, quantity, user_id, username, role,
                component="Whole Blood"):
    """Match up to `quantity` units (earliest expiry first) and issue them to a new request.
    Returns {"request_id": int | None, "units": [chosen units]}.
    `units` is empty (and nothing is saved) when no compatible unit is in stock.
    Raises EngineError (a RuntimeError) if the C++ engine fails.
    """
    today = date.today().isoformat()
    candidates = [
        u for u in queries.get_blood_units("All", "Available")
        if u["expiry_date"] >= today and u["component"] == component
    ]

    chosen = []
    while len(chosen) < quantity:
        best = find_best_compatible_unit(blood_group, candidates)
        if best is None:
            break
        chosen.append(best)
        candidates = [u for u in candidates if u["unit_id"] != best["unit_id"]]

    if not chosen:
        return {"request_id": None, "units": []}

    request_id = queries.create_request_and_issue(
        hospital_id, "Not specified", blood_group, component, quantity, "Normal",
        [u["unit_id"] for u in chosen], user_id,
    )
    log_action(user_id, username, role, "Issue Blood",
               f"Issued {len(chosen)} {blood_group} unit(s) to {hospital_name}")
    return {"request_id": request_id, "units": chosen}
