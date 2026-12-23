from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.services.auth_service import hospital_required, get_current_user
from app.services.query_service import get_doctors_by_hospital, get_appointments_by_hospital, create_doctor_record, get_doctor_details, get_user_details
from app.services.booking_service import parse_availability
from firebase_admin import auth

hospital_bp = Blueprint('hospital', __name__)

@hospital_bp.route('/dashboard')
@hospital_required
def dashboard():
    hospital_user = get_current_user()
    hospital_id = hospital_user.id
    
    doctors = get_doctors_by_hospital(hospital_id)
    appointments = get_appointments_by_hospital(hospital_id)
    
    # Resolve relational strings
    for appt in appointments:
        doc = get_doctor_details(appt.get('doctor_id'))
        appt['doctor_name'] = doc.get('name') if doc else 'Unknown Doctor'
        
        patient = get_user_details(appt.get('user_id'))
        appt['patient_name'] = patient.get('name') if patient else 'Unknown Patient'
        
    return render_template('hospital/dashboard.html', doctors=doctors, appointments=appointments)

@hospital_bp.route('/doctor/add', methods=['POST'])
@hospital_required
def add_doctor():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    specialization = request.form.get('specialization')
    availability = request.form.get('availability', '09:00-17:00')
    
    hospital_user = get_current_user()
    hospital_id = hospital_user.id
    
    if not parse_availability(availability):
        flash('Availability must look like 09:00-17:00.', 'error')
        return redirect(url_for('hospital.dashboard'))
    
    if name and email and password and specialization:
        try:
            # Create the Firebase Auth User
            doc_auth = auth.create_user(
                email=email,
                password=password,
                display_name=name
            )
            # Create Doctor Document mapping to this hospital
            create_doctor_record(doc_auth.uid, name, email, specialization, hospital_id, availability)
            flash('Doctor registered successfully.', 'success')
        except Exception as e:
            flash(f'Failed to register doctor: {str(e)}', 'error')
            
    return redirect(url_for('hospital.dashboard'))
