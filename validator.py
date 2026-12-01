import json
import os
import uuid
from typing import Any, Dict

DB_PATH = "/tmp/incidents.json"
ALLOWED_UNIT_TYPES = {"AMBULANCE", "FIRE_RESCUE", "TRAFFIC_PATROL"}
MAX_AUTONOMOUS_UNITS = 2


def load_records(db_path: str = DB_PATH) -> Dict[str, Any]:
    if not os.path.exists(db_path):
        return {}
    with open(db_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_records(records: Dict[str, Any], db_path: str = DB_PATH) -> None:
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)


def validate_and_dispatch(
    location: str,
    unit_type: str,
    units: int,
    notes: str = "",
    db_path: str = DB_PATH,
) -> str:
    if not location or not location.strip():
        return "DENIED: MISSING_LOCATION"

    normalized_type = unit_type.strip().upper()
    if normalized_type not in ALLOWED_UNIT_TYPES:
        return "DENIED: INVALID_UNIT_TYPE"

    if not isinstance(units, int) or units < 1 or units > MAX_AUTONOMOUS_UNITS:
        return "DENIED: ESCALATE_TO_SUPERVISOR"

    records = load_records(db_path)
    inc_id = "INC-" + uuid.uuid4().hex[:6].upper()
    records[inc_id] = {
        "id": inc_id,
        "location": location.strip(),
        "unit_type": normalized_type,
        "units": units,
        "notes": notes,
        "status": "DISPATCHED",
    }
    save_records(records, db_path)
    return f"APPROVED: {inc_id}"


def lookup_incident(inc_id: str, db_path: str = DB_PATH) -> Any:
    records = load_records(db_path)
    return records.get(inc_id.strip().upper(), "NOT_FOUND")


if __name__ == "__main__":
    print(validate_and_dispatch("GS Road, Guwahati", "AMBULANCE", 1, "Road accident"))
    print(validate_and_dispatch("", "AMBULANCE", 1))
    print(validate_and_dispatch("Paltan Bazaar", "FIRE_RESCUE", 5))