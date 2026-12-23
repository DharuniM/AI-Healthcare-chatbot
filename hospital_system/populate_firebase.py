import os
import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase Admin SDK using the same credential path
cred_path = os.path.join(os.path.dirname(__file__), 'firebase-credentials.json')
cred = credentials.Certificate(cred_path)
firebase_admin.initialize_app(cred)

db = firestore.client()

# Sample data for 6 hospitals and their doctors
hospitals_data = [
    {
        "name": "City Central Clinic",
        "location": "Downtown",
        "doctors": [
            {"name": "Dr. Sarah Jenkins", "specialization": "Cardiologist", "availability": "09:00-17:00"},
            {"name": "Dr. Robert Chen", "specialization": "General Physician", "availability": "08:00-16:00"}
        ]
    },
    {
        "name": "St. Jude Hospital",
        "location": "Northside",
        "doctors": [
            {"name": "Dr. Emily Taylor", "specialization": "Pediatrician", "availability": "09:00-15:00"},
            {"name": "Dr. William Vance", "specialization": "Dermatologist", "availability": "10:00-18:00"}
        ]
    },
    {
        "name": "Grace Medical Center",
        "location": "Eastside",
        "doctors": [
            {"name": "Dr. Amanda Ross", "specialization": "Neurologist", "availability": "09:00-17:00"},
            {"name": "Dr. David Kim", "specialization": "Orthopedic", "availability": "09:00-16:00"}
        ]
    },
    {
        "name": "Metro Health Hospital",
        "location": "West End",
        "doctors": [
            {"name": "Dr. Michael Jordan", "specialization": "Sports Medicine", "availability": "08:00-14:00"},
            {"name": "Dr. Lisa Ray", "specialization": "Gynecology", "availability": "11:00-19:00"}
        ]
    },
    {
        "name": "Pinecrest Memorial Hospital",
        "location": "South Hills",
        "doctors": [
            {"name": "Dr. Thomas Miller", "specialization": "Oncologist", "availability": "09:00-17:00"},
            {"name": "Dr. Susan Boyle", "specialization": "Psychiatrist", "availability": "10:00-16:00"}
        ]
    },
    {
        "name": "Valley View Medical Center",
        "location": "Valley District",
        "doctors": [
            {"name": "Dr. James Wilson", "specialization": "Endocrinologist", "availability": "09:00-17:00"},
            {"name": "Dr. Patricia Miller", "specialization": "Ophthalmologist", "availability": "08:00-16:00"}
        ]
    }
]

def populate():
    if input("This DELETES all hospitals and doctors. Type YES to continue: ") != "YES":
        return
    print("Clearing any existing hospitals and doctors...")
    
    # Optional: clear existing records to start fresh
    docs_hospitals = db.collection('hospitals').stream()
    for doc in docs_hospitals:
        db.collection('hospitals').document(doc.id).delete()
        
    docs_doctors = db.collection('doctors').stream()
    for doc in docs_doctors:
        db.collection('doctors').document(doc.id).delete()

    print("Adding 6 hospitals and their doctors to Firestore...")
    for hosp in hospitals_data:
        # Add hospital
        hosp_ref = db.collection('hospitals').document()
        hosp_ref.set({
            "name": hosp["name"],
            "location": hosp["location"]
        })
        print(f"Added Hospital: {hosp['name']} (ID: {hosp_ref.id})")
        
        # Add doctors for this hospital
        for doc in hosp["doctors"]:
            doc_ref = db.collection('doctors').document()
            doc_ref.set({
                "name": doc["name"],
                "specialization": doc["specialization"],
                "hospital_id": hosp_ref.id,
                "availability": doc["availability"]
            })
            print(f"  -> Added Doctor: {doc['name']} ({doc['specialization']})")

    print("\nDatabase successfully seeded with sample hospital & doctor data!")

if __name__ == '__main__':
    populate()
