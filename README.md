# 🏥 Hospital Management System (HMS)

A complete, production-style Hospital Management System built with Flask, SQLAlchemy, and vanilla JavaScript.

## ✨ Features

- **4 User Roles**: Admin, Doctor, Receptionist, Patient
- **Role-based dashboards** with analytics and Chart.js charts
- **Secure authentication** with password hashing and session management
- **Self-registration** with admin approval workflow
- **Profile picture uploads** (JPG/PNG, max 2MB)
- **Appointment management** with conflict prevention
- **Prescription system** for doctors
- **Billing system** with printable invoices
- **CSV export** for patients, appointments, and bills
- **Search and pagination** across all data tables
- **Audit logging** for important actions
- **Responsive design** with modern medical theme
- **REST API endpoints** returning JSON

## 🛠️ Tech Stack

- **Backend**: Python Flask, Flask-Login, Flask-SQLAlchemy
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Charts**: Chart.js
- **Icons**: FontAwesome 6

## 🚀 Quick Setup

### 1. Clone and navigate
```bash
cd hospital_management
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create default avatar
Place any 200x200 PNG image named `default_avatar.png` in: