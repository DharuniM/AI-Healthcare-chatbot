# Intelligent Healthcare Chatbot

Flask app for hospital search and appointment booking, with a Gemini-powered health chatbot.
Data and login use Firebase (Firestore and Authentication).

## Setup
1. `cd hospital_system`
2. `python -m venv venv`, then `venv\\Scripts\\activate` (Windows) or `source venv/bin/activate`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill it in.
5. In the Firebase console, create a service account key and save it as `firebase-credentials.json`. Never commit it.
6. Enable Email/Password and Google sign-in, and publish `firestore.rules`.
7. `python create_super_admin.py` (first time only)
8. `python run.py`, then open http://localhost:5000

## Roles
Super admin creates hospitals, hospitals create doctors, patients sign in with Google and book.

## Known limitations
- Two requests at exactly the same moment could book the same slot.
- Forms have no CSRF tokens (cookies are SameSite=Lax).
