from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.services.auth_service import super_admin_required, get_current_user
from app.services.query_service import get_hospitals, create_hospital_record
from firebase_admin import auth

super_admin_bp = Blueprint('super_admin', __name__)

@super_admin_bp.route('/dashboard')
@super_admin_required
def dashboard():
    hospitals = get_hospitals()
    return render_template('super_admin/dashboard.html', hospitals=hospitals)

@super_admin_bp.route('/hospital/add', methods=['POST'])
@super_admin_required
def add_hospital():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    user = get_current_user()
    location = request.form.get('location', '').strip()
    
    if name and email and password:
        try:
            # Create the Firebase Auth User
            hospital_auth = auth.create_user(
                email=email,
                password=password,
                display_name=name
            )
            # Create the Hospital Document
            create_hospital_record(hospital_auth.uid, name, email, user.id, location)
            flash('Hospital registered successfully.', 'success')
        except Exception as e:
            flash(f'Failed to register hospital: {str(e)}', 'error')
            
    return redirect(url_for('super_admin.dashboard'))
