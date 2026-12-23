import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from app.firebase_config import db

sessions = db.collection("chat_sessions").stream()
count = 0
for s in sessions:
    s.reference.delete()
    count += 1
print(f"Cleared {count} stale chat session(s).")
