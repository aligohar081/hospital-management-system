from app import create_app
from app.models import User
from app.extensions import db

app = create_app()

with app.app_context():
    existing = User.query.filter_by(role='admin').first()
    if existing:
        print(f"Admin already exists: {existing.username}")
    else:
        admin = User(
            username="admin",
            email="admin@hospital.com",
            role="admin",
            is_approved=True
        )
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("Admin created!")
        print("Login with -> username: admin | password: admin123")