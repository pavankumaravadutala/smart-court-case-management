
import json
from pathlib import Path
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
CASES_FILE = DATA / "cases.json"
MESSAGES_FILE = DATA / "messages.json"

USERS = {
    "judge": {
        "password": "judge123",
        "role": "Judge",
        "name": "Demo Judge"
    },
    "advocate": {
        "password": "adv123",
        "role": "Advocate",
        "name": "Demo Advocate"
    },
    "police": {
        "password": "police123",
        "role": "Police",
        "name": "Demo Police Officer"
    },
    "victim": {
        "password": "victim123",
        "role": "Victim",
        "name": "Demo Victim"
    },
    "court": {
        "password": "court123",
        "role": "Court Staff",
        "name": "Demo Court Staff"
    },
}


def _read(path, default):
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        path.write_text(
            json.dumps(default, indent=2),
            encoding="utf-8"
        )

    try:
        return json.loads(
            path.read_text(encoding="utf-8")
        )
    except (json.JSONDecodeError, OSError):
        return default


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)

    temp = path.with_suffix(".tmp")

    temp.write_text(
        json.dumps(value, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    temp.replace(path)


# ---------------- CASE STORAGE ----------------

def load_cases():
    return _read(CASES_FILE, [])


def save_case(case):
    cases = load_cases()

    existing = next(
        (
            i for i, c in enumerate(cases)
            if c["case_id"] == case["case_id"]
        ),
        None
    )

    if existing is None:
        cases.append(case)
    else:
        cases[existing] = case

    _write(CASES_FILE, cases)


# ---------------- MESSAGE STORAGE ----------------

def load_messages():
    return _read(MESSAGES_FILE, [])


def add_message(case_id, sender, role, body):
    messages = load_messages()

    messages.append({
        "case_id": case_id,
        "sender": sender,
        "role": role,
        "body": body,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

    _write(MESSAGES_FILE, messages)


# ---------------- CASE PERMISSIONS ----------------

def can_view_case(user, case):
    role = user.get("role")

    if role in ["Judge", "Court Staff"]:
        return True

    if role == "Advocate":
        return case.get("owner") == user.get("username")

    if role == "Police":
        return (
            case.get("police_access", False)
            or case.get("owner") == user.get("username")
        )

    if role == "Victim":
        return case.get("victim_access", False)

    return False


def visible_cases(user):
    return [
        case for case in load_cases()
        if can_view_case(user, case)
    ]


# ---------------- DELETE PERMISSIONS ----------------

def can_delete_case(user, case):
    role = user.get("role")
    username = user.get("username")

    # Judge can delete any case
    if role == "Judge":
        return True

    # Advocate and Court Staff can delete only their own cases
    if role in ["Advocate", "Court Staff"]:
        return case.get("owner") == username

    # Police and Victim cannot delete cases
    return False


# ---------------- DELETE CASE ----------------

def delete_case(case_id, user):
    cases = load_cases()

    target = next(
        (
            case for case in cases
            if case.get("case_id") == case_id
        ),
        None
    )

    if target is None:
        return False, "Case not found."

    if not can_delete_case(user, target):
        return False, "You are not authorised to delete this case."

    # Delete the case record
    updated_cases = [
        case for case in cases
        if case.get("case_id") != case_id
    ]

    _write(CASES_FILE, updated_cases)

    # Delete messages associated with this case
    messages = load_messages()

    updated_messages = [
        message for message in messages
        if message.get("case_id") != case_id
    ]

    _write(MESSAGES_FILE, updated_messages)

    return True, "Case and related messages deleted successfully."
