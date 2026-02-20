"""
Admin routes: dashboard, manage doctors/receptionists/patients, approvals, reports.
"""
import csv
import io
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, Response)
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models import User, Doctor, Patient, Appointment, Bill, AuditLog
from app.utils import role_required, save_profile_image, log_audit

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    """Admin dashboard with analytics."""
    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    total_receptionists = User.query.filter_by(role='receptionist', is_approved=True).count()
    total_appointments = Appointment.query.count()
    pending_approvals = User.query.filter_by(is_approved=False).filter(
        User.role.in_(['doctor', 'receptionist'])).count()

    # Revenue
    total_revenue = db.session.query(db.func.sum(Bill.amount)).filter_by(status='Paid').scalar() or 0
    pending_revenue = db.session.query(db.func.sum(Bill.amount)).filter_by(status='Unpaid').scalar() or 0

    # Recent appointments
    recent_appointments = Appointment.query.order_by(
        Appointment.created_at.desc()).limit(5).all()

    # Status counts for chart
    pending_apt = Appointment.query.filter_by(status='Pending').count()
    completed_apt = Appointment.query.filter_by(status='Completed').count()
    cancelled_apt = Appointment.query.filter_by(status='Cancelled').count()

    return render_template('admin/dashboard.html',
                           total_patients=total_patients,
                           total_doctors=total_doctors,
                           total_receptionists=total_receptionists,
                           total_appointments=total_appointments,
                           pending_approvals=pending_approvals,
                           total_revenue=total_revenue,
                           pending_revenue=pending_revenue,
                           recent_appointments=recent_appointments,
                           pending_apt=pending_apt,
                           completed_apt=completed_apt,
                           cancelled_apt=cancelled_apt)


@admin_bp.route('/doctors')
@login_required
@role_required('admin')
def doctors():
    """List all doctors with search and pagination."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)

    query = Doctor.query.join(User)
    if search:
        query = query.filter(
            db.or_(
                User.username.ilike(f'%{search}%'),
                Doctor.specialization.ilike(f'%{search}%')
            )
        )
    doctors_paginated = query.paginate(page=page, per_page=10, error_out=False)
    return render_template('admin/doctors.html', doctors=doctors_paginated, search=search)


@admin_bp.route('/doctors/add', methods=['POST'])
@login_required
@role_required('admin')
def add_doctor():
    """Admin adds a new doctor directly (auto-approved)."""
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    specialization = request.form.get('specialization', '').strip()
    phone = request.form.get('phone', '').strip()

    if User.query.filter_by(username=username).first():
        flash('Username already exists.', 'danger')
        return redirect(url_for('admin.doctors'))
    if User.query.filter_by(email=email).first():
        flash('Email already registered.', 'danger')
        return redirect(url_for('admin.doctors'))

    profile_image = 'default_avatar.png'
    if 'profile_image' in request.files:
        saved = save_profile_image(request.files['profile_image'])
        if saved:
            profile_image = saved

    user = User(
        username=username, email=email,
        password=generate_password_hash(password),
        role='doctor', profile_image=profile_image, is_approved=True
    )
    db.session.add(user)
    db.session.flush()

    doctor = Doctor(user_id=user.id, specialization=specialization, phone=phone)
    db.session.add(doctor)
    db.session.commit()

    log_audit(current_user.id, current_user.username, f'Added doctor: {username}')
    flash('Doctor added successfully.', 'success')
    return redirect(url_for('admin.doctors'))


@admin_bp.route('/doctors/edit/<int:doctor_id>', methods=['POST'])
@login_required
@role_required('admin')
def edit_doctor(doctor_id):
    """Edit a doctor's details."""
    doctor = Doctor.query.get_or_404(doctor_id)
    doctor.specialization = request.form.get('specialization', doctor.specialization)
    doctor.phone = request.form.get('phone', doctor.phone)
    doctor.user.email = request.form.get('email', doctor.user.email)
    db.session.commit()

    log_audit(current_user.id, current_user.username,
              f'Edited doctor: {doctor.user.username}')
    flash('Doctor updated successfully.', 'success')
    return redirect(url_for('admin.doctors'))


@admin_bp.route('/doctors/delete/<int:doctor_id>', methods=['POST'])
@login_required
@role_required('admin')
def delete_doctor(doctor_id):
    """Delete a doctor and associated user account."""
    doctor = Doctor.query.get_or_404(doctor_id)
    username = doctor.user.username
    user = doctor.user
    db.session.delete(user)
    db.session.commit()

    log_audit(current_user.id, current_user.username, f'Deleted doctor: {username}')
    flash('Doctor deleted successfully.', 'success')
    return redirect(url_for('admin.doctors'))


@admin_bp.route('/receptionists')
@login_required
@role_required('admin')
def receptionists():
    """List all receptionists."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)

    query = User.query.filter_by(role='receptionist', is_approved=True)
    if search:
        query = query.filter(User.username.ilike(f'%{search}%'))
    receptionists_paginated = query.paginate(page=page, per_page=10, error_out=False)
    return render_template('admin/receptionists.html',
                           receptionists=receptionists_paginated, search=search)


@admin_bp.route('/receptionists/add', methods=['POST'])
@login_required
@role_required('admin')
def add_receptionist():
    """Admin adds a receptionist directly."""
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')

    if User.query.filter_by(username=username).first():
        flash('Username already exists.', 'danger')
        return redirect(url_for('admin.receptionists'))

    profile_image = 'default_avatar.png'
    if 'profile_image' in request.files:
        saved = save_profile_image(request.files['profile_image'])
        if saved:
            profile_image = saved

    user = User(
        username=username, email=email,
        password=generate_password_hash(password),
        role='receptionist', profile_image=profile_image, is_approved=True
    )
    db.session.add(user)
    db.session.commit()

    log_audit(current_user.id, current_user.username, f'Added receptionist: {username}')
    flash('Receptionist added successfully.', 'success')
    return redirect(url_for('admin.receptionists'))


@admin_bp.route('/receptionists/delete/<int:user_id>', methods=['POST'])
@login_required
@role_required('admin')
def delete_receptionist(user_id):
    """Delete a receptionist."""
    user = User.query.get_or_404(user_id)
    if user.role != 'receptionist':
        abort(403)
    username = user.username
    db.session.delete(user)
    db.session.commit()

    log_audit(current_user.id, current_user.username, f'Deleted receptionist: {username}')
    flash('Receptionist deleted successfully.', 'success')
    return redirect(url_for('admin.receptionists'))


@admin_bp.route('/patients')
@login_required
@role_required('admin')
def patients():
    """List all patients."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)

    query = Patient.query
    if search:
        query = query.filter(
            db.or_(
                Patient.name.ilike(f'%{search}%'),
                Patient.phone.ilike(f'%{search}%')
            )
        )
    patients_paginated = query.order_by(Patient.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False)
    return render_template('admin/patients.html', patients=patients_paginated, search=search)


@admin_bp.route('/appointments')
@login_required
@role_required('admin')
def appointments():
    """View all appointments."""
    page = request.args.get('page', 1, type=int)
    appointments_paginated = Appointment.query.order_by(
        Appointment.date.desc()).paginate(page=page, per_page=10, error_out=False)
    return render_template('admin/appointments.html', appointments=appointments_paginated)


@admin_bp.route('/bills')
@login_required
@role_required('admin')
def bills():
    """View all bills."""
    page = request.args.get('page', 1, type=int)
    bills_paginated = Bill.query.order_by(
        Bill.date.desc()).paginate(page=page, per_page=10, error_out=False)
    return render_template('admin/bills.html', bills=bills_paginated)


@admin_bp.route('/approvals')
@login_required
@role_required('admin')
def approvals():
    """View pending approval requests."""
    pending_users = User.query.filter_by(is_approved=False).filter(
        User.role.in_(['doctor', 'receptionist'])).all()
    return render_template('admin/approvals.html', pending_users=pending_users)


@admin_bp.route('/approve/<int:user_id>', methods=['POST'])
@login_required
@role_required('admin')
def approve_user(user_id):
    """Approve a pending user."""
    user = User.query.get_or_404(user_id)
    user.is_approved = True
    db.session.commit()

    log_audit(current_user.id, current_user.username,
              f'Approved {user.role}: {user.username}')
    flash(f'{user.username} has been approved.', 'success')
    return redirect(url_for('admin.approvals'))


@admin_bp.route('/reject/<int:user_id>', methods=['POST'])
@login_required
@role_required('admin')
def reject_user(user_id):
    """Reject and delete a pending user."""
    user = User.query.get_or_404(user_id)
    username = user.username
    db.session.delete(user)
    db.session.commit()

    log_audit(current_user.id, current_user.username,
              f'Rejected {user.role}: {username}')
    flash(f'{username} has been rejected.', 'info')
    return redirect(url_for('admin.approvals'))


@admin_bp.route('/profile')
@login_required
@role_required('admin')
def profile():
    """Admin profile page."""
    return render_template('admin/profile.html')


@admin_bp.route('/export/patients')
@login_required
@role_required('admin')
def export_patients():
    """Export patients list as CSV."""
    patients_list = Patient.query.all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Name', 'Age', 'Gender', 'Phone', 'Address', 'Created'])
    for p in patients_list:
        writer.writerow([p.id, p.name, p.age, p.gender, p.phone, p.address,
                         p.created_at.strftime('%Y-%m-%d')])

    log_audit(current_user.id, current_user.username, 'Exported patients CSV')
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment;filename=patients_report.csv'}
    )


@admin_bp.route('/export/appointments')
@login_required
@role_required('admin')
def export_appointments():
    """Export appointments as CSV."""
    appts = Appointment.query.all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Patient', 'Doctor', 'Date', 'Status', 'Notes'])
    for a in appts:
        writer.writerow([a.id, a.patient.name, a.doctor.user.username,
                         a.date.strftime('%Y-%m-%d %H:%M'), a.status, a.notes or ''])

    log_audit(current_user.id, current_user.username, 'Exported appointments CSV')
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment;filename=appointments_report.csv'}
    )


@admin_bp.route('/export/bills')
@login_required
@role_required('admin')
def export_bills():
    """Export bills as CSV."""
    all_bills = Bill.query.all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Patient', 'Amount', 'Status', 'Date', 'Description'])
    for b in all_bills:
        writer.writerow([b.id, b.patient.name, b.amount, b.status,
                         b.date.strftime('%Y-%m-%d'), b.description or ''])

    log_audit(current_user.id, current_user.username, 'Exported bills CSV')
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment;filename=bills_report.csv'}
    )