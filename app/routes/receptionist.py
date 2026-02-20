"""
Receptionist routes: register patients, book appointments, generate bills.
"""
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Patient, Doctor, Appointment, Bill
from app.utils import role_required, log_audit

receptionist_bp = Blueprint('receptionist', __name__, url_prefix='/receptionist')


@receptionist_bp.route('/dashboard')
@login_required
@role_required('receptionist')
def dashboard():
    """Receptionist dashboard."""
    total_patients = Patient.query.count()
    today_appointments = Appointment.query.filter(
        db.func.date(Appointment.date) == datetime.today().date()
    ).count()
    pending_bills = Bill.query.filter_by(status='Unpaid').count()

    recent_patients = Patient.query.order_by(
        Patient.created_at.desc()).limit(5).all()

    return render_template('receptionist/dashboard.html',
                           total_patients=total_patients,
                           today_appointments=today_appointments,
                           pending_bills=pending_bills,
                           recent_patients=recent_patients)


@receptionist_bp.route('/patients/register', methods=['GET', 'POST'])
@login_required
@role_required('receptionist')
def register_patient():
    """Register a new patient."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        age = request.form.get('age', 0, type=int)
        gender = request.form.get('gender', '')
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()

        patient = Patient(name=name, age=age, gender=gender,
                          phone=phone, address=address)
        db.session.add(patient)
        db.session.commit()

        log_audit(current_user.id, current_user.username,
                  f'Registered patient: {name}')
        flash('Patient registered successfully.', 'success')
        return redirect(url_for('receptionist.register_patient'))

    return render_template('receptionist/register_patient.html')


@receptionist_bp.route('/appointments/book', methods=['GET', 'POST'])
@login_required
@role_required('receptionist')
def book_appointment():
    """Book a new appointment with conflict prevention."""
    patients = Patient.query.order_by(Patient.name).all()
    doctors = Doctor.query.join(Doctor.user).filter(
        Doctor.user.has(is_approved=True)).all()

    if request.method == 'POST':
        patient_id = request.form.get('patient_id', 0, type=int)
        doctor_id = request.form.get('doctor_id', 0, type=int)
        date_str = request.form.get('date', '')

        try:
            appt_date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format.', 'danger')
            return render_template('receptionist/book_appointment.html',
                                   patients=patients, doctors=doctors)

        # Conflict prevention: check if doctor has appointment within 30 minutes
        from datetime import timedelta
        conflict = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status != 'Cancelled',
            Appointment.date.between(
                appt_date - timedelta(minutes=30),
                appt_date + timedelta(minutes=30)
            )
        ).first()

        if conflict:
            flash('Appointment conflict! Doctor already has an appointment near that time.', 'danger')
            return render_template('receptionist/book_appointment.html',
                                   patients=patients, doctors=doctors)

        appointment = Appointment(
            patient_id=patient_id, doctor_id=doctor_id,
            date=appt_date, status='Pending'
        )
        db.session.add(appointment)
        db.session.commit()

        log_audit(current_user.id, current_user.username,
                  f'Booked appointment #{appointment.id}')
        flash('Appointment booked successfully.', 'success')
        return redirect(url_for('receptionist.book_appointment'))

    return render_template('receptionist/book_appointment.html',
                           patients=patients, doctors=doctors)


@receptionist_bp.route('/bills', methods=['GET'])
@login_required
@role_required('receptionist')
def bills():
    """View and manage bills."""
    page = request.args.get('page', 1, type=int)
    bills_paginated = Bill.query.order_by(
        Bill.date.desc()).paginate(page=page, per_page=10, error_out=False)
    patients = Patient.query.order_by(Patient.name).all()
    return render_template('receptionist/bills.html',
                           bills=bills_paginated, patients=patients)


@receptionist_bp.route('/bills/generate', methods=['POST'])
@login_required
@role_required('receptionist')
def generate_bill():
    """Generate a new bill for a patient."""
    patient_id = request.form.get('patient_id', 0, type=int)
    amount = request.form.get('amount', 0.0, type=float)
    description = request.form.get('description', '').strip()

    bill = Bill(patient_id=patient_id, amount=amount,
                status='Unpaid', description=description)
    db.session.add(bill)
    db.session.commit()

    log_audit(current_user.id, current_user.username,
              f'Generated bill #{bill.id} for patient #{patient_id}')
    flash('Bill generated successfully.', 'success')
    return redirect(url_for('receptionist.bills'))


@receptionist_bp.route('/bills/<int:bill_id>/pay', methods=['POST'])
@login_required
@role_required('receptionist')
def mark_paid(bill_id):
    """Mark a bill as paid."""
    bill = Bill.query.get_or_404(bill_id)
    bill.status = 'Paid'
    db.session.commit()

    log_audit(current_user.id, current_user.username,
              f'Marked bill #{bill_id} as paid')
    flash('Bill marked as paid.', 'success')
    return redirect(url_for('receptionist.bills'))


@receptionist_bp.route('/bills/<int:bill_id>/invoice')
@login_required
@role_required('receptionist')
def invoice(bill_id):
    """View printable invoice."""
    bill = Bill.query.get_or_404(bill_id)
    return render_template('receptionist/invoice.html', bill=bill)


@receptionist_bp.route('/profile')
@login_required
@role_required('receptionist')
def profile():
    """Receptionist profile."""
    return render_template('receptionist/profile.html')