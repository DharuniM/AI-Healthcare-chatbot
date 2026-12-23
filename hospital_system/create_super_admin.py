import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import config  # loads .env first
from app.firebase_config import db
from firebase_admin import auth

def create_initial_super_admin(email, password, name):
    try:
        # Create Firebase Auth user
        user = auth.create_user(
            email=email,
            password=password,
            display_name=name
        )
        # Create corresponding Firestore document
        db.collection("users").document(user.uid).set({
            "name": name,
            "email": email,
            "role": "SUPER_ADMIN",
            "auth_provider": "password"
        })
        
        db.collection("admin").document(user.uid).set({
            "email": email,
            "role": "SUPER_ADMIN"
        })
        print(f"✅ Successfully created SUPER_ADMIN with UID: {user.uid}")
        
    except Exception as e:
        print(f"❌ Error creating super admin: {str(e)}")

if __name__ == "__main__":
    print("= Super Admin Bootstrapper =")
    admin_email = input("Enter email for super admin: ")
    admin_password = input("Enter password (min 6 chars): ")
    admin_name = input("Enter name: ")
    create_initial_super_admin(admin_email, admin_password, admin_name)
