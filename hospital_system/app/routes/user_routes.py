from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.services.auth_service import user_required, get_current_user
from app.services.query_service import get_appointments_by_user, get_doctor_details, get_hospital_details, get_users_count, get_hospitals
from app.services.booking_service import create_appointment, validate_slot

user_bp = Blueprint('user', __name__)

@user_bp.route('/dashboard')
@user_required
def dashboard():
    user = get_current_user()
    appointments = get_appointments_by_user(user.id)
    
    # Resolve doctor objects for template
    for appt in appointments:
        doc = get_doctor_details(appt.get('doctor_id'))
        appt['doctor'] = doc if doc else {'name': 'Unknown Doctor', 'specialization': 'Unknown'}
            
    return render_template('user/dashboard.html', appointments=appointments,
                           hospital_count=len(get_hospitals()), patient_count=get_users_count())

@user_bp.route('/book/<doctor_id>', methods=['GET', 'POST'])
@user_required
def book_appointment(doctor_id):
    doctor = get_doctor_details(doctor_id)
    if not doctor:
        flash("Doctor doesn't exist", "error")
        return redirect(url_for('main.index'))
        
    hospital = get_hospital_details(doctor.get('hospital_id'))
    doctor['hospital'] = hospital if hospital else {'name': 'Unknown Hospital'}
    
    if request.method == 'POST':
        time_iso = request.form.get('time') # Should come from form as ISO string or parseable
        
        if not time_iso:
            flash('Time is required.', 'error')
            return redirect(url_for('user.book_appointment', doctor_id=doctor_id))
            
        error = validate_slot(doctor, time_iso)
        if error:
            flash(error, 'error')
            return redirect(url_for('user.book_appointment', doctor_id=doctor_id))
            
        user = get_current_user()
        create_appointment(user.id, doctor_id, doctor.get('hospital_id'), time_iso)
        
        flash('Appointment booked successfully! Status is PENDING.', 'success')
        return redirect(url_for('user.dashboard'))
            
    return render_template('user/book_appointment.html', doctor=doctor)
