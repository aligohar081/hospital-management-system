"""
Patient routes: dashboard, appointments, prescriptions, bills.
"""
from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from app.models import Patient, Appointment, Bill
from app.utils import role_required

patient_bp = Blueprint('patient', __name__, url_prefix='/patient')


@patient_bp.route('/dashboard')
@login_required
@role_required('patient')
def dashboard():
    """Patient dashboard - shows linked patient info."""
    # For simplicity, patient user links by username matching patient name
    # In production, add a user_id FK to patients table
    patient = Patient.query.filter_by(name=current_user.username).first()
    appointments = []
    bills = []
    if patient:
        appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(
            Appointment.date.desc()).limit(5).all()
        bills = Bill.query.filter_by(patient_id=patient.id).order_by(
            Bill.date.desc()).limit(5).all()

    return render_template('patient/dashboard.html', patient=patient,
                           appointments=appointments, bills=bills)


@patient_bp.route('/appointments')
@login_required
@role_required('patient')
def appointments():
    """View appointment history."""
    patient = Patient.query.filter_by(name=current_user.username).first()
    page = request.args.get('page', 1, type=int)
    if patient:
        appts = Appointment.query.filter_by(patient_id=patient.id).order_by(
            Appointment.date.desc()).paginate(page=page, per_page=10, error_out=False)
    else:
        appts = None
    return render_template('patient/appointments.html', appointments=appts, patient=patient)


@patient_bp.route('/prescriptions')
@login_required
@role_required('patient')
def prescriptions():
    """View prescriptions."""
    patient = Patient.query.filter_by(name=current_user.username).first()
    prescription_list = []
    if patient:
        appointments = Appointment.query.filter_by(patient_id=patient.id).all()
        for appt in appointments:
            if appt.prescription:
                prescription_list.append({
                    'date': appt.date,
                    'doctor': appt.doctor.user.username,
                    'notes': appt.prescription.notes,
                    'medicines': appt.prescription.medicines
                })
    return render_template('patient/prescriptions.html', prescriptions=prescription_list)


@patient_bp.route('/bills')
@login_required
@role_required('patient')
def bills():
    """View bills."""
    patient = Patient.query.filter_by(name=current_user.username).first()
    page = request.args.get('page', 1, type=int)
    if patient:
        bills_paginated = Bill.query.filter_by(patient_id=patient.id).order_by(
            Bill.date.desc()).paginate(page=page, per_page=10, error_out=False)
    else:
        bills_paginated = None
    return render_template('patient/bills.html', bills=bills_paginated)


@patient_bp.route('/profile')
@login_required
@role_required('patient')
def profile():
    """Patient profile."""
    patient = Patient.query.filter_by(name=current_user.username).first()
    return render_template('patient/profile.html', patient=patient)