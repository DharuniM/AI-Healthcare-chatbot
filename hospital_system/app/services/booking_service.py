import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from app.firebase_config import db

SLOT_MINUTES = 30
TIMEZONE = ZoneInfo(os.environ.get("APP_TIMEZONE", "Asia/Kolkata"))


def now_local():
    return datetime.now(TIMEZONE).replace(tzinfo=None)


def parse_availability(text):
    try:
        start, end = [datetime.strptime(p.strip(), "%H:%M").time() for p in text.split("-")]
    except (ValueError, AttributeError):
        return None
    return (start, end) if start < end else None


def validate_slot(doctor, time_iso):
    """Return an error message, or None if the slot can be booked."""
    try:
        when = datetime.fromisoformat(time_iso)
    except (ValueError, TypeError):
        return "Invalid date or time."
    if when.tzinfo:
        return "Invalid date or time."
    if when <= now_local():
        return "Cannot book appointments in the past."
    hours = parse_availability(doctor.get("availability") or "09:00-17:00")
    if hours and not hours[0] <= when.time() < hours[1]:
        return f"Doctor is only available between {doctor.get('availability')}."
    docs = db.collection("appointments").where("doctor_id", "==", doctor["id"]).stream()
    for doc in docs:
        data = doc.to_dict()
        if data.get("status") == "CANCELLED":
            continue
        try:
            other = datetime.fromisoformat(data["time"])
        except (KeyError, ValueError, TypeError):
            continue
        if abs(other - when) < timedelta(minutes=SLOT_MINUTES):
            return "That time slot is already booked for this doctor."
    return None


def create_appointment(user_id, doctor_id, hospital_id, time_iso):
    _, ref = db.collection("appointments").add({
        "user_id": user_id,
        "doctor_id": doctor_id,
        "hospital_id": hospital_id,
        "time": time_iso,
        "status": "PENDING",
        "created_at": now_local().isoformat(),
    })
    return ref.id
