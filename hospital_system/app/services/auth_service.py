import functools
from flask import session, redirect, url_for, flash
from firebase_admin import auth
from app.firebase_config import db

class CurrentUser:
    def __init__(self, uid, email, name, role):
        self.id = uid
        self.email = email
        self.name = name
        self.role = role
        
    def is_super_admin(self):
        return self.role in ['SUPER_ADMIN', 'ADMIN']
        
    def is_hospital(self):
        return self.role == 'HOSPITAL'
        
    def is_doctor(self):
        return self.role == 'DOCTOR'
        
    def is_user(self):
        return self.role == 'USER'
        
    @property
    def is_authenticated(self):
        return True

def get_current_user():
    if 'user_uid' in session:
        try:
            return CurrentUser(
                uid=session['user_uid'], 
                email=session.get('user_email', ''), 
                name=session.get('user_name', 'Unknown User'), 
                role=session.get('user_role', 'USER')
            )
        except Exception:
            pass
    return None

def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_uid' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def super_admin_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user or not user.is_super_admin():
            flash('Super Admin access required.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def hospital_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user or not user.is_hospital():
            flash('Hospital Admin access required.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user or not user.is_doctor():
            flash('Doctor access required.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def user_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user or not user.is_user():
            flash('Patient access required.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function
