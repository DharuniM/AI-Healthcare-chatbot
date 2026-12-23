import re
from datetime import datetime, timedelta
from html import escape
from app.firebase_config import db
from app.services.chatbot import get_chatbot_response
from app.services.query_service import get_hospitals, get_all_doctors, get_doctor_details
from app.services.booking_service import validate_slot, create_appointment, now_local

BOOKING_RE = re.compile(r"\b(book|booking|appointment|schedule|consultation|see a doctor|meet with)\b", re.I)


def _has_word(phrase, text):
    return bool(phrase) and re.search(rf"(?<!\w){re.escape(phrase.lower())}(?!\w)", text.lower()) is not None


def _parse_date(text):
    text = text.lower()
    today = now_local().date()
    if "tomorrow" in text:
        return (today + timedelta(days=1)).isoformat()
    if _has_word("today", text):
        return today.isoformat()
    match = re.search(r"\d{4}-\d{2}-\d{2}", text)
    if match:
        try:
            return datetime.strptime(match.group(), "%Y-%m-%d").date().isoformat()
        except ValueError:
            return None
    return None


def _parse_time(text, bare_hour=False):
    text = re.sub(r"\d{4}-\d{2}-\d{2}", " ", text.lower())
    match = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b", text) or re.search(r"\b(\d{1,2}):(\d{2})\b", text)
    if not match and bare_hour:
        match = re.fullmatch(r"\s*(\d{1,2})\s*", text)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2)) if match.re.groups > 1 and match.group(2) else 0
    suffix = match.group(3) if match.re.groups > 2 else None
    if suffix:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if suffix == "pm" else 0)
    if hour > 23 or minute > 59:
        return None
    return f"{hour:02d}:{minute:02d}"


def _fill(data, message, hospitals, doctors):
    """Copy whatever booking details the message contains into data."""
    for spec in sorted({d.get("specialization") or "" for d in doctors}, key=len, reverse=True):
        if _has_word(spec, message):
            data["specialization"] = spec
            break
    for h in hospitals:
        if _has_word(h.get("name"), message):
            data["hospital_id"] = h["id"]
            break
    matches = []
    for d in doctors:
        short = re.sub(r"^dr\.?\s*", "", d.get("name") or "", flags=re.I)
        if _has_word(short, message) or _has_word(short.split(" ")[0] if short else "", message):
            matches.append(d)
    if data.get("hospital_id"):
        matches = [d for d in matches if d.get("hospital_id") == data["hospital_id"]]
    if len(matches) == 1:
        d = matches[0]
        data.update(doctor_id=d["id"], hospital_id=d.get("hospital_id"), specialization=d.get("specialization"))
    date = _parse_date(message)
    if date:
        data["date"] = date


def _bullets(items):
    return "<br>".join(f"\u2022 <strong>{escape(str(i))}</strong>" for i in items)


def _advance(data, hospitals, doctors):
    """Ask for the next missing detail. Returns (step, reply)."""
    spec = data.get("specialization")
    if not spec:
        options = sorted({d.get("specialization") for d in doctors if d.get("specialization")})
        return "ASK_SPECIALIZATION", "Which specialization do you need?<br>" + _bullets(options)
    matching = [d for d in doctors if (d.get("specialization") or "").lower() == spec.lower()]
    hospital = next((h for h in hospitals if h["id"] == data.get("hospital_id")), None)
    note = ""
    if hospital and not any(d.get("hospital_id") == hospital["id"] for d in matching):
        note = f"{escape(hospital['name'])} has no {escape(spec)}.<br>"
        hospital = None
        data.pop("hospital_id")
    if not hospital:
        ids = {d.get("hospital_id") for d in matching}
        return "ASK_HOSPITAL", note + "Which hospital?<br>" + _bullets(h["name"] for h in hospitals if h["id"] in ids)
    here = [d for d in matching if d.get("hospital_id") == hospital["id"]]
    doctor = next((d for d in here if d["id"] == data.get("doctor_id")), None)
    if not doctor:
        data.pop("doctor_id", None)
        return "ASK_DOCTOR", "Which doctor?<br>" + _bullets(d["name"] for d in here)
    if not data.get("date"):
        return "ASK_DATE", "What date? (today, tomorrow or YYYY-MM-DD)"
    if not data.get("time"):
        return "ASK_TIME", f"What time? Available {escape(doctor.get('availability') or '09:00-17:00')}"
    error = validate_slot(doctor, f"{data['date']}T{data['time']}:00")
    if error:
        data.pop("time")
        if data["date"] < now_local().date().isoformat():
            data.pop("date")
            return "ASK_DATE", escape(error) + " Please give another date."
        return "ASK_TIME", escape(error) + " Please give another time."
    return "CONFIRM_BOOKING", (f"Book <strong>{escape(doctor['name'])}</strong> at <strong>{escape(hospital['name'])}</strong> "
                               f"on <strong>{data['date']}</strong> at <strong>{data['time']}</strong>? (Yes/No)")


def process_chat_message(user_id, message, db_context="", can_book=True):
    ref = db.collection("chat_sessions").document(user_id) if user_id else None
    snapshot = ref.get() if ref else None
    state = (snapshot.to_dict() if snapshot and snapshot.exists else {}) or {}
    history = state.get("history", [])
    step = state.get("step")
    data = state.get("data") or {}
    text = message.strip().lower()

    def reply(response, step=None, data=None):
        if ref:
            turns = history + [{"role": "user", "content": message}, {"role": "model", "content": response}]
            saved = {"history": turns[-20:]}
            if step:
                saved.update(step=step, data=data)
            ref.set(saved)
        return response

    if not step:
        if not BOOKING_RE.search(text):
            return reply(get_chatbot_response(message, history=history, db_context=db_context))
        if not user_id:
            return "Please log in to book appointments."
        if not can_book:
            return "Only patient accounts can book appointments."
        data = {}
    elif re.search(r"\b(cancel|restart|stop|exit)\b", text):
        return reply("Booking cancelled. How else can I help?")

    hospitals, doctors = get_hospitals(), get_all_doctors()

    if step == "CONFIRM_BOOKING":
        if re.fullmatch(r"(yes|y|yes please|confirm|ok|okay|sure)[.! ]*", text):
            doctor = get_doctor_details(data.get("doctor_id"))
            iso = f"{data.get('date')}T{data.get('time')}:00"
            error = validate_slot(doctor, iso) if doctor else "That doctor is no longer available."
            if error:
                return reply(escape(error) + " Please start the booking again.")
            create_appointment(user_id, doctor["id"], doctor.get("hospital_id"), iso)
            return reply(f"Booked with <strong>{escape(doctor['name'])}</strong> on {iso.replace('T', ' ')[:16]}. "
                         "Status is PENDING until the doctor confirms.")
        if re.fullmatch(r"(no|n|nope|no thanks)[.! ]*", text):
            return reply("Booking cancelled. Anything else?")
        return reply("Please reply Yes or No.", step, data)

    _fill(data, message, hospitals, doctors)
    time = _parse_time(message, bare_hour=step == "ASK_TIME")
    if time:
        data["time"] = time
    new_step, response = _advance(data, hospitals, doctors)
    return reply(response, new_step, data)
