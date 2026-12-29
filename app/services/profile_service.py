import json
from datetime import date, timedelta
from app.database.connection import get_connection, init_db

init_db()


LIST_FIELDS = (
    "preferred_foods",
    "avoided_foods",
    "food_allergies",
)


def serialize_profile(row):
    profile = dict(row)

    for field in LIST_FIELDS:
        profile[field] = json.loads(profile[field] or "[]")

    profile["notifications_enabled"] = bool(
        profile["notifications_enabled"]
    )

    profile["profile_completed"] = bool(
        profile["display_name"]
        and profile["last_menstrual_period"]
    )

    return profile


def get_profile():
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM user_profile WHERE id = 1"
        ).fetchone()

    return serialize_profile(row)


def update_profile(data):
    lmp = data.get("last_menstrual_period")

    if lmp:
        lmp_date = date.fromisoformat(str(lmp))

        if lmp_date > date.today():
            raise ValueError("LMP cannot be a future date.")

        estimated_due_date = lmp_date + timedelta(days=280)
    else:
        estimated_due_date = None

    dob = data.get("date_of_birth")

    if dob:
        dob_date = date.fromisoformat(str(dob))

        if dob_date > date.today():
            raise ValueError("Date of birth cannot be a future date.")

    values = {
        "display_name": data.get("display_name"),
        "date_of_birth": dob,
        "last_menstrual_period": lmp,
        "estimated_due_date": (
            estimated_due_date.isoformat()
            if estimated_due_date else None
        ),
        "pregnancy_number": data.get("pregnancy_number"),
        "pregnancy_type": data.get("pregnancy_type"),
        "dietary_pattern": data.get("dietary_pattern"),
        "preferred_foods": json.dumps(
            data.get("preferred_foods", [])
        ),
        "avoided_foods": json.dumps(
            data.get("avoided_foods", [])
        ),
        "food_allergies": json.dumps(
            data.get("food_allergies", [])
        ),
        "language": data.get("language", "en"),
        "notifications_enabled": int(
            data.get("notifications_enabled", True)
        ),
    }

    with get_connection() as connection:
        connection.execute("""
            UPDATE user_profile
            SET
                display_name = :display_name,
                date_of_birth = :date_of_birth,
                last_menstrual_period = :last_menstrual_period,
                estimated_due_date = :estimated_due_date,
                pregnancy_number = :pregnancy_number,
                pregnancy_type = :pregnancy_type,
                dietary_pattern = :dietary_pattern,
                preferred_foods = :preferred_foods,
                avoided_foods = :avoided_foods,
                food_allergies = :food_allergies,
                language = :language,
                notifications_enabled = :notifications_enabled,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
        """, values)

    return get_profile()
