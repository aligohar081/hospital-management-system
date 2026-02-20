"""
Doctor routes: dashboard, appointments, prescriptions, patient history.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Doctor, Appointment, Prescription, Patient
from app.utils import role_required, log_audit

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')


@doctor_bp.route('/dashboard')
@login_required
@role_required('doctor')
def dashboard():
    """Doctor dashboard showing today's stats."""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    total_appointments = Appointment.query.filter_by(doctor_id=doctor.id).count()
    pending = Appointment.query.filter_by(doctor_id=doctor.id, status='Pending').count()
    completed = Appointment.query.filter_by(doctor_id=doctor.id, status='Completed').count()

    recent = Appointment.query.filter_by(doctor_id=doctor.id).order_by(
        Appointment.date.desc()).limit(5).all()

    return render_template('doctor/dashboard.html', doctor=doctor,
                           total_appointments=total_appointments,
                           pending=pending, completed=completed,
                           recent=recent)


@doctor_bp.route('/appointments')
@login_required
@role_required('doctor')
def appointments():
    """View all assigned appointments."""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '', type=str)

    query = Appointment.query.filter_by(doctor_id=doctor.id)
    if status_filter:
        query = query.filter_by(status=status_filter)

    appointments_paginated = query.order_by(
        Appointment.date.desc()).paginate(page=page, per_page=10, error_out=False)
    return render_template('doctor/appointments.html',
                           appointments=appointments_paginated,
                           status_filter=status_filter)


@doctor_bp.route('/appointments/<int:appt_id>/update', methods=['POST'])
@login_required
@role_required('doctor')
def update_appointment(appt_id):
    """Update appointment status and notes."""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appt = Appointment.query.filter_by(id=appt_id, doctor_id=doctor.id).first_or_404()

    new_status = request.form.get('status', appt.status)
    notes = request.form.get('notes', '')

    appt.status = new_status
    appt.notes = notes
    db.session.commit()

    log_audit(current_user.id, current_user.username,
              f'Updated appointment {appt_id} to {new_status}')
    flash('Appointment updated.', 'success')
    return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/appointments/<int:appt_id>/prescribe', methods=['POST'])
@login_required
@role_required('doctor')
def add_prescription(appt_id):
    """Add or update a prescription for an appointment."""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appt = Appointment.query.filter_by(id=appt_id, doctor_id=doctor.id).first_or_404()

    notes = request.form.get('prescription_notes', '')
    medicines = request.form.get('medicines', '')

    if appt.prescription:
        appt.prescription.notes = notes
        appt.prescription.medicines = medicines
    else:
        prescription = Prescription(
            appointment_id=appt.id, notes=notes, medicines=medicines
        )
        db.session.add(prescription)

    db.session.commit()

    log_audit(current_user.id, current_user.username,
              f'Added prescription for appointment {appt_id}')
    flash('Prescription saved.', 'success')
    return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/patient/<int:patient_id>/history')
@login_required
@role_required('doctor')
def patient_history(patient_id):
    """View a patient's appointment history."""
    patient = Patient.query.get_or_404(patient_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    history = Appointment.query.filter_by(
        patient_id=patient_id, doctor_id=doctor.id
    ).order_by(Appointment.date.desc()).all()
    return render_template('doctor/patient_history.html',
                           patient=patient, history=history)


@doctor_bp.route('/profile')
@login_required
@role_required('doctor')
def profile():
    """Doctor profile page."""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    return render_template('doctor/profile.html', doctor=doctor)