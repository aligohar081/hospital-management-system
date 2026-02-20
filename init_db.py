"""
Database initialization script.
Run: python init_db.py
"""
import os
import sys
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from app.extensions import db
from app.models import User, Doctor, Patient, Appointment, Prescription, Bill, AuditLog


def init_database():
    app = create_app()

    with app.app_context():
        # Drop all and recreate
        db.drop_all()
        db.create_all()
        print("✅ All tables created.")

        # ---- Admin ----
        admin = User(
            username='admin',
            email='admin@hospital.com',
            password=generate_password_hash('admin123'),
            role='admin',
            profile_image='default_avatar.png',
            is_approved=True
        )
        db.session.add(admin)
        db.session.flush()

        # ---- Doctors ----
        doctor_data = [
            ('dr_smith', 'smith@hospital.com', 'Cardiology', '555-0101'),
            ('dr_jones', 'jones@hospital.com', 'Neurology', '555-0102'),
            ('dr_patel', 'patel@hospital.com', 'Orthopedics', '555-0103'),
            ('dr_wilson', 'wilson@hospital.com', 'Dermatology', '555-0104'),
            ('dr_chen', 'chen@hospital.com', 'Pediatrics', '555-0105'),
        ]

        doctors = []
        for username, email, spec, phone in doctor_data:
            user = User(
                username=username,
                email=email,
                password=generate_password_hash('doctor123'),
                role='doctor',
                profile_image='default_avatar.png',
                is_approved=True
            )
            db.session.add(user)
            db.session.flush()
            doctor = Doctor(user_id=user.id, specialization=spec, phone=phone)
            db.session.add(doctor)
            db.session.flush()
            doctors.append(doctor)

        # Pending doctor
        pend_user = User(
            username='dr_pending', email='pending@hospital.com',
            password=generate_password_hash('doctor123'),
            role='doctor', profile_image='default_avatar.png', is_approved=False
        )
        db.session.add(pend_user)
        db.session.flush()
        db.session.add(Doctor(user_id=pend_user.id, specialization='General Medicine', phone='555-0199'))

        # ---- Receptionists ----
        for uname, em in [('sarah_r', 'sarah@hospital.com'), ('mike_r', 'mike@hospital.com')]:
            db.session.add(User(
                username=uname, email=em,
                password=generate_password_hash('recep123'),
                role='receptionist', profile_image='default_avatar.png', is_approved=True
            ))

        db.session.add(User(
            username='jane_pending', email='jane_pending@hospital.com',
            password=generate_password_hash('recep123'),
            role='receptionist', profile_image='default_avatar.png', is_approved=False
        ))

        # ---- Patient User ----
        pat_user = User(
            username='John Doe', email='johndoe@email.com',
            password=generate_password_hash('patient123'),
            role='patient', profile_image='default_avatar.png', is_approved=True
        )
        db.session.add(pat_user)

        # ---- Patients ----
        patients_data = [
            ('John Doe', 35, 'Male', '555-1001', '123 Main St'),
            ('Jane Smith', 28, 'Female', '555-1002', '456 Oak Ave'),
            ('Robert Brown', 52, 'Male', '555-1003', '789 Pine Rd'),
            ('Emily Davis', 41, 'Female', '555-1004', '101 Elm Blvd'),
            ('Michael Wilson', 63, 'Male', '555-1005', '202 Maple Dr'),
            ('Sarah Johnson', 29, 'Female', '555-1006', '303 Cedar Ln'),
            ('David Lee', 47, 'Male', '555-1007', '404 Birch St'),
            ('Lisa Anderson', 33, 'Female', '555-1008', '505 Walnut Ave'),
        ]

        patients = []
        for name, age, gender, phone, address in patients_data:
            p = Patient(name=name, age=age, gender=gender, phone=phone, address=address)
            db.session.add(p)
            patients.append(p)

        db.session.flush()

        # ---- Appointments ----
        now = datetime.utcnow()
        appts_data = [
            (0, 0, -10, 'Completed', 'Regular cardiac checkup.'),
            (1, 1, -8, 'Completed', 'Migraine consultation.'),
            (2, 2, -5, 'Completed', 'Knee pain evaluation.'),
            (3, 3, -3, 'Completed', 'Skin rash examination.'),
            (4, 0, -1, 'Pending', 'BP follow-up.'),
            (5, 4, 1, 'Pending', None),
            (6, 1, 2, 'Pending', None),
            (7, 2, 3, 'Pending', None),
            (0, 0, 5, 'Pending', None),
            (1, 3, -15, 'Cancelled', 'Patient cancelled.'),
        ]

        appointments = []
        for pi, di, delta, status, notes in appts_data:
            a = Appointment(
                patient_id=patients[pi].id,
                doctor_id=doctors[di].id,
                date=now + timedelta(days=delta),
                status=status,
                notes=notes
            )
            db.session.add(a)
            appointments.append(a)

        db.session.flush()

        # ---- Prescriptions ----
        rx_data = [
            (0, 'Cardiac checkup normal.', 'Aspirin 75mg daily, Atorvastatin 20mg'),
            (1, 'Chronic migraine.', 'Sumatriptan 50mg, Propranolol 40mg'),
            (2, 'Mild osteoarthritis.', 'Ibuprofen 400mg, Calcium supplement'),
            (3, 'Contact dermatitis.', 'Hydrocortisone 1% cream, Cetirizine 10mg'),
        ]

        for ai, notes, meds in rx_data:
            db.session.add(Prescription(
                appointment_id=appointments[ai].id,
                notes=notes, medicines=meds
            ))

        # ---- Bills ----
        bills_data = [
            (0, 150.00, 'Paid', 'Cardiac Consultation'),
            (1, 200.00, 'Paid', 'Neurology Consultation'),
            (2, 350.00, 'Unpaid', 'Orthopedic Eval + X-Ray'),
            (3, 120.00, 'Paid', 'Dermatology Consultation'),
            (4, 180.00, 'Unpaid', 'Cardiac Follow-up'),
            (5, 100.00, 'Unpaid', 'Pediatric Consultation'),
            (0, 75.00, 'Paid', 'Lab Tests'),
            (6, 250.00, 'Unpaid', 'Neuro Consultation + MRI'),
        ]

        for pi, amount, status, desc in bills_data:
            db.session.add(Bill(
                patient_id=patients[pi].id,
                amount=amount, status=status, description=desc
            ))

        # ---- Audit Log ----
        db.session.add(AuditLog(user_id=admin.id, username='admin', action='System initialized'))

        db.session.commit()

        print("✅ Sample data inserted!")
        print()
        print("=" * 50)
        print("  🏥 HMS - Login Credentials")
        print("=" * 50)
        print("  Admin:        admin / admin123")
        print("  Doctor:       dr_smith / doctor123")
        print("  Receptionist: sarah_r / recep123")
        print("  Patient:      John Doe / patient123")
        print("=" * 50)


if __name__ == '__main__':
    init_database()