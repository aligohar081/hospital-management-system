"""
Authentication routes: login, registration, logout.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db
from app.models import User, Doctor
from app.utils import save_profile_image, log_audit

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def index():
    """Redirect to login or dashboard."""
    if current_user.is_authenticated:
        return redirect(url_for(f'{current_user.role}.dashboard'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if current_user.is_authenticated:
        return redirect(url_for(f'{current_user.role}.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            if user.role != 'admin' and not user.is_approved:
                flash('Your account is pending admin approval.', 'warning')
                return render_template('auth/login.html')

            login_user(user)
            log_audit(user.id, user.username, f'Logged in as {user.role}')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for(f'{user.role}.dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/register/doctor', methods=['GET', 'POST'])
def register_doctor():
    """Doctor self-registration (pending approval)."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        specialization = request.form.get('specialization', '').strip()
        phone = request.form.get('phone', '').strip()

        # Validation
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return render_template('auth/register_doctor.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('auth/register_doctor.html')

        # Handle profile image
        profile_image = 'default_avatar.png'
        if 'profile_image' in request.files:
            saved = save_profile_image(request.files['profile_image'])
            if saved:
                profile_image = saved

        # Create user and doctor profile
        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            role='doctor',
            profile_image=profile_image,
            is_approved=False
        )
        db.session.add(user)
        db.session.flush()  # Get user.id

        doctor = Doctor(user_id=user.id, specialization=specialization, phone=phone)
        db.session.add(doctor)
        db.session.commit()

        log_audit(user.id, username, 'Doctor registration submitted (pending approval)')
        flash('Registration submitted! Please wait for admin approval.', 'info')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_doctor.html')


@auth_bp.route('/register/receptionist', methods=['GET', 'POST'])
def register_receptionist():
    """Receptionist self-registration (pending approval)."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return render_template('auth/register_receptionist.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('auth/register_receptionist.html')

        profile_image = 'default_avatar.png'
        if 'profile_image' in request.files:
            saved = save_profile_image(request.files['profile_image'])
            if saved:
                profile_image = saved

        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            role='receptionist',
            profile_image=profile_image,
            is_approved=False
        )
        db.session.add(user)
        db.session.commit()

        log_audit(user.id, username, 'Receptionist registration submitted (pending approval)')
        flash('Registration submitted! Please wait for admin approval.', 'info')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_receptionist.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Log the user out."""
    log_audit(current_user.id, current_user.username, 'Logged out')
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))