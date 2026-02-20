"""
RESTful API endpoints returning JSON data.
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required
from app.models import Patient, Doctor, Appointment
from app.utils import role_required

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/patients')
@login_required
def get_patients():
    """GET /api/patients - returns patient list as JSON."""
    search = request.args.get('search', '', type=str)
    query = Patient.query
    if search:
        query = query.filter(Patient.name.ilike(f'%{search}%'))

    patients = query.order_by(Patient.name).all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'age': p.age,
        'gender': p.gender,
        'phone': p.phone,
        'address': p.address
    } for p in patients])


@api_bp.route('/doctors')
@login_required
def get_doctors():
    """GET /api/doctors - returns doctor list as JSON."""
    doctors = Doctor.query.all()
    return jsonify([{
        'id': d.id,
        'username': d.user.username,
        'email': d.user.email,
        'specialization': d.specialization,
        'phone': d.phone
    } for d in doctors])


@api_bp.route('/appointments')
@login_required
def get_appointments():
    """GET /api/appointments - returns appointments as JSON."""
    status = request.args.get('status', '', type=str)
    query = Appointment.query
    if status:
        query = query.filter_by(status=status)

    appointments = query.order_by(Appointment.date.desc()).all()
    return jsonify([{
        'id': a.id,
        'patient': a.patient.name,
        'doctor': a.doctor.user.username,
        'date': a.date.strftime('%Y-%m-%d %H:%M'),
        'status': a.status,
        'notes': a.notes
    } for a in appointments])