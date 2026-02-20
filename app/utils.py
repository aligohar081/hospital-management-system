"""
Utility functions for the HMS application.
"""
import os
import logging
from functools import wraps
from uuid import uuid4
from flask import current_app, abort, flash
from flask_login import current_user
from app.extensions import db
from app.models import AuditLog

# Configure logging
logger = logging.getLogger('hms')


def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def save_profile_image(file):
    """
    Save an uploaded profile image with a unique filename.
    Returns the filename or None if invalid.
    """
    if file and file.filename and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid4().hex}.{ext}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        logger.info(f"Profile image saved: {filename}")
        return filename
    return None


def role_required(*roles):
    """
    Decorator to restrict route access to specific user roles.
    Usage: @role_required('admin', 'doctor')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(403)
            if current_user.role not in roles:
                abort(403)
            if current_user.role != 'admin' and not current_user.is_approved:
                flash('Your account is pending approval.', 'warning')
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def log_audit(user_id, username, action):
    """Record an action in the audit log."""
    try:
        entry = AuditLog(user_id=user_id, username=username, action=action)
        db.session.add(entry)
        db.session.commit()
        logger.info(f"AUDIT: {username} - {action}")
    except Exception as e:
        logger.error(f"Audit log error: {e}")
        db.session.rollback()