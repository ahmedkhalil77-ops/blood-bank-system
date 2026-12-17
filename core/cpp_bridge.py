import datetime
import subprocess
import sys, os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
from database.db_manager import get_blood_units


def find_best_compatible_unit(requested_blood_type: str, component: str = "Whole Blood"):
    today_str = datetime.date.today().isoformat()
    units = [
        u for u in get_blood_units(blood_type="All", status="Available")
        if u["expiry_date"] >= today_str and u["component"] == component
    ]
    if not units:
        return None

    # Prepare the input text to send to the C++ engine
    lines = [f"{requested_blood_type} {len(units)}"]
    for u in units:
        lines.append(f"{u['unit_id']} {u['blood_type']} {u['expiry_date']}")
    input_data = "\n".join(lines) + "\n"

    # Run the .exe file using an absolute path and pass the data via stdin
    exe_path = os.path.join(BASE_DIR, "cpp_engine", "ds_engine.exe")
    result = subprocess.run(
        [exe_path],
        input=input_data,
        text=True,
        capture_output=True,
        check=True
    )    # Run the .exe file using an absolute path and pass the data via stdin
    exe_path = os.path.join(BASE_DIR, "cpp_engine", "ds_engine.exe")
    try:
        result = subprocess.run(
            [exe_path],
            input=input_data,
            text=True,
            capture_output=True,
            check=True,
            timeout=10
        )
    except OSError:
        raise RuntimeError("C++ engine not found or cannot run: cpp_engine/ds_engine.exe (Windows only). Compile cpp_engine/ds_engine.cpp first.")
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(f"C++ engine failed: {error}")

    
    output = result.stdout.strip()
    if output == "NONE" or not output:
        return None

    unit_id_str, blood_type, expiry_date = output.split("|")
    return {
        "unit_id": int(unit_id_str),
        "blood_type": blood_type,
        "expiry_date": expiry_date
    }


if __name__ == "__main__":
# Quick test: request blood type A+
    best = find_best_compatible_unit("A+")
    print("Best matched unit from C++ Engine:", best)
    