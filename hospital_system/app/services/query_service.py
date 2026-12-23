from app.firebase_config import db
from datetime import datetime

# --- FETCH OPERATIONS ---
def get_hospitals():
    docs = db.collection("hospitals").stream()
    return [{**doc.to_dict(), "id": doc.id} for doc in docs]

def get_doctors_by_hospital(hospital_id):
    docs = db.collection("doctors").where("hospital_id", "==", hospital_id).stream()
    return [{**doc.to_dict(), "id": doc.id} for doc in docs]

def get_all_doctors():
    docs = db.collection("doctors").stream()
    return [{**doc.to_dict(), "id": doc.id} for doc in docs]

def search_doctors(query_specialization):
    docs = db.collection("doctors").where("specialization", "==", query_specialization).stream()
    return [{**doc.to_dict(), "id": doc.id} for doc in docs]

def get_appointments_by_hospital(hospital_id):
    docs = db.collection("appointments").where("hospital_id", "==", hospital_id).stream()
    return [{**doc.to_dict(), "id": doc.id} for doc in docs]

def get_appointments_by_doctor(doctor_id):
    docs = db.collection("appointments").where("doctor_id", "==", doctor_id).stream()
    return [{**doc.to_dict(), "id": doc.id} for doc in docs]

def get_appointments_by_user(user_id):
    docs = db.collection("appointments").where("user_id", "==", user_id).stream()
    appts = [{**doc.to_dict(), "id": doc.id} for doc in docs]
    # Sort descending locally since Firebase requires complex indexes for multi-field filtering
    appts.sort(key=lambda x: str(x.get('time', '')), reverse=True)
    return appts

def get_users_count():
    return sum(1 for _ in db.collection("users").where("role", "==", "USER").stream())

def get_appointment(appt_id):
    doc = db.collection("appointments").document(appt_id).get()
    return {**doc.to_dict(), "id": doc.id} if doc.exists else None

def get_user_details(user_id):
    doc = db.collection("users").document(user_id).get()
    return {**doc.to_dict(), "id": doc.id} if doc.exists else None

def get_doctor_details(doctor_id):
    doc = db.collection("doctors").document(doctor_id).get()
    return {**doc.to_dict(), "id": doc.id} if doc.exists else None

def get_hospital_details(hospital_id):
    doc = db.collection("hospitals").document(hospital_id).get()
    return {**doc.to_dict(), "id": doc.id} if doc.exists else None

# --- WRITE OPERATIONS ---
def create_hospital_record(uid, name, email, super_admin_id, location=""):
    db.collection("hospitals").document(uid).set({
        "name": name,
        "email": email,
        "role": "HOSPITAL",
        "location": location,
        "created_by": super_admin_id
    })
    # Also write to users collection to unify auth lookup
    db.collection("users").document(uid).set({
        "name": name,
        "email": email,
        "role": "HOSPITAL"
    })

def create_doctor_record(uid, name, email, specialization, hospital_id, availability="09:00-17:00"):
    db.collection("doctors").document(uid).set({
        "name": name,
        "email": email,
        "specialization": specialization,
        "hospital_id": hospital_id,
        "availability": availability,
        "role": "DOCTOR"
    })
    db.collection("users").document(uid).set({
        "name": name,
        "email": email,
        "role": "DOCTOR"
    })

def update_appointment_status(appt_id, status, message=None):
    if status in ["PENDING", "CONFIRMED", "CANCELLED"]:
        update_data = {"status": status}
        if message:
            update_data["doctor_message"] = message
        db.collection("appointments").document(appt_id).update(update_data)

