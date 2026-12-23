from flask import Blueprint, render_template, redirect, url_for, flash, request, session, jsonify, current_app
from firebase_admin import auth
from app.firebase_config import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login')
def login():
    if 'user_uid' in session:
        return redirect(url_for('main.index'))
    return render_template('auth/login.html')

@auth_bp.route('/api/sessionLogin', methods=['POST'])
def session_login():
    data = request.get_json(silent=True) or {}
    id_token = data.get('idToken')
    
    try:
        # Verify the token against Firebase Admin SDK (allow up to 60s of clock skew)
        decoded_token = auth.verify_id_token(id_token, clock_skew_seconds=60)
        uid = decoded_token['uid']
        email = decoded_token.get('email', '')
        name = decoded_token.get('name', 'User')
        
        # Check Firestore across all distinct db buckets for the user identity
        user_doc = db.collection('users').document(uid).get()
        admin_doc = db.collection('admin').document(uid).get()
        hospital_doc = db.collection('hospitals').document(uid).get()
        doctor_doc = db.collection('doctors').document(uid).get()
        
        if admin_doc.exists:
            role = admin_doc.to_dict().get('role', 'SUPER_ADMIN')
        elif hospital_doc.exists:
            role = hospital_doc.to_dict().get('role', 'HOSPITAL')
        elif doctor_doc.exists:
            role = doctor_doc.to_dict().get('role', 'DOCTOR')
        elif user_doc.exists:
            role = user_doc.to_dict().get('role', 'USER')
        else:
            # If Google Sign-in creates a new patient, they default to USER role
            role = 'USER'
            db.collection('users').document(uid).set({
                'name': name,
                'email': email,
                'role': role,
                'auth_provider': 'google'
            })
            
        # Secure the session
        session.clear()
        session['user_uid'] = uid
        session['user_email'] = email
        session['user_name'] = name
        session['user_role'] = role
        
        # Determine redirection
        if role in ['SUPER_ADMIN', 'ADMIN']:
            next_url = url_for('super_admin.dashboard')
        elif role == 'HOSPITAL':
            next_url = url_for('hospital.dashboard')
        elif role == 'DOCTOR':
            next_url = url_for('doctor.dashboard')
        else:
            next_url = url_for('user.dashboard')
            
        return jsonify({'status': 'success', 'redirect': next_url}), 200
        
    except Exception:
        current_app.logger.exception('Login failed')
        return jsonify({'status': 'error', 'message': 'Could not verify your login.'}), 401

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('main.index'))
