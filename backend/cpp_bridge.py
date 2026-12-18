import os
import subprocess

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE_PATH = os.path.join(PROJECT_ROOT, "cpp_engine", "ds_engine.exe")

COMPATIBLE_DONORS = {
    "O-":  ["O-"],
    "O+":  ["O+", "O-"],
    "A-":  ["A-", "O-"],
    "A+":  ["A+", "A-", "O+", "O-"],
    "B-":  ["B-", "O-"],
    "B+":  ["B+", "B-", "O+", "O-"],
    "AB-": ["AB-", "A-", "B-", "O-"],
    "AB+": ["AB+", "AB-", "A+", "A-", "B+", "B-", "O+", "O-"],
}

class EngineError(RuntimeError):
    """The C++ engine is missing, crashed or timed out."""

def find_best_compatible_unit(requested_blood_type: str, units: list):
    """Ask the C++ engine for the compatible unit that expires first (FEFO).
    `units` is a list of dicts with unit_id, blood_type and expiry_date.
    Returns the chosen unit as a dict, or None if nothing is compatible.
    This module never touches the database - the caller supplies the units.
    """
    if not units:
        return None

    lines = [f"{requested_blood_type} {len(units)}"]
    for u in units:
        lines.append(f"{u['unit_id']} {u['blood_type']} {u['expiry_date']}")
    input_data = "\n".join(lines) + "\n"

    try:
        result = subprocess.run([ENGINE_PATH], input=input_data, text=True,
                                capture_output=True, check=True, timeout=10)
    except OSError:
        raise EngineError("C++ engine not found or cannot run: cpp_engine/ds_engine.exe "
                          "(Windows only). Compile cpp_engine/ds_engine.cpp first.")
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise EngineError(f"C++ engine failed: {error}")

    output = result.stdout.strip()
    if not output or output == "NONE":
        return None

    unit_id, blood_type, expiry_date = output.split("|")
    return {"unit_id": int(unit_id), "blood_type": blood_type, "expiry_date": expiry_date}