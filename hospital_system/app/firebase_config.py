import firebase_admin
from firebase_admin import credentials, firestore
import os

# Initialize Firebase Admin SDK
cred_path = os.environ.get('FIREBASE_CREDENTIALS') or os.path.join(
    os.path.dirname(os.path.dirname(__file__)), 'firebase-credentials.json')

try:
    cred = credentials.Certificate(cred_path)
    firebase_app = firebase_admin.initialize_app(cred)
except ValueError:
    # App already initialized
    firebase_app = firebase_admin.get_app()

db = firestore.client()

# Firebase Web Config for REST API (Client-side emulation on backend)
FIREBASE_WEB_CONFIG = {
  "apiKey": "AIzaSyDfaoD0fHryXomUS56Y-fkmdhDqlA9x9Kw",
  "authDomain": "hospitaldatabase-a14a7.firebaseapp.com",
  "projectId": "hospitaldatabase-a14a7",
  "storageBucket": "hospitaldatabase-a14a7.firebasestorage.app",
  "messagingSenderId": "1084828317522",
  "appId": "1:1084828317522:web:e06c91a1930e950b386c8b",
  "measurementId": "G-BL0LS4RS4F"
}
