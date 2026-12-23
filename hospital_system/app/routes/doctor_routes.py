from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.services.auth_service import doctor_required, get_current_user
from app.services.query_service import get_appointments_by_doctor, update_appointment_status, get_user_details, get_appointment
from flask import abort

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route('/dashboard')
@doctor_required
def dashboard():
    doctor_user = get_current_user()
    doctor_id = doctor_user.id
    
    appointments = get_appointments_by_doctor(doctor_id)
    
    # Resolve patient names
    for appt in appointments:
        patient = get_user_details(appt.get('user_id'))
        appt['patient_name'] = patient.get('name') if patient else 'Unknown Patient'
        
    return render_template('doctor/dashboard.html', appointments=appointments)

@doctor_bp.route('/appointment/<appt_id>/status', methods=['POST'])
@doctor_required
def update_status(appt_id):
    # Determine which action button was clicked
    action = request.form.get('action')
    message = request.form.get('message', '').strip()
    appt = get_appointment(appt_id)
    if not appt or appt.get('doctor_id') != get_current_user().id:
        abort(403)
    if appt.get('status') != 'PENDING':
        flash('This appointment has already been handled.', 'error')
        return redirect(url_for('doctor.dashboard'))
    
    if action == 'CONFIRM':
        if not message:
            message = "Your appointment booking confirmed"
        update_appointment_status(appt_id, 'CONFIRMED', message)
        flash('Appointment confirmed.', 'success')
    elif action == 'CANCEL':
        update_appointment_status(appt_id, 'CANCELLED', message)
        flash('Appointment cancelled.', 'info')
        
    return redirect(url_for('doctor.dashboard'))
