/**
 * Hospital Management System - Main JavaScript
 * Handles: sidebar toggle, modals, form validation, alerts auto-dismiss
 */

document.addEventListener('DOMContentLoaded', function () {

    // ========================================
    // SIDEBAR TOGGLE (Mobile responsive)
    // ========================================
    const menuToggle = document.getElementById('menuToggle');
    const sidebar = document.getElementById('sidebar');

    if (menuToggle && sidebar) {
        menuToggle.addEventListener('click', function (e) {
            e.stopPropagation();
            sidebar.classList.toggle('active');
        });

        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', function (e) {
            if (window.innerWidth <= 768 && sidebar.classList.contains('active')) {
                if (!sidebar.contains(e.target) && e.target !== menuToggle) {
                    sidebar.classList.remove('active');
                }
            }
        });
    }

    // ========================================
    // ACTIVE NAV LINK HIGHLIGHTING
    // ========================================
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');

    navLinks.forEach(function (link) {
        if (link.getAttribute('href') === currentPath) {
            link.style.background = 'rgba(255, 255, 255, 0.15)';
            link.style.color = '#fff';
            link.style.fontWeight = '600';
        }
    });

    // ========================================
    // AUTO-DISMISS FLASH MESSAGES
    // ========================================
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(function () {
                alert.remove();
            }, 300);
        }, 5000);
    });

    // ========================================
    // FORM VALIDATION
    // ========================================

    // Login form validation
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function (e) {
            const username = document.getElementById('username').value.trim();
            const password = document.getElementById('password').value;

            if (username.length < 1) {
                e.preventDefault();
                showFormError('username', 'Username is required.');
                return;
            }
            if (password.length < 1) {
                e.preventDefault();
                showFormError('password', 'Password is required.');
                return;
            }
        });
    }

    // Doctor registration form validation
    const registerDoctorForm = document.getElementById('registerDoctorForm');
    if (registerDoctorForm) {
        registerDoctorForm.addEventListener('submit', function (e) {
            if (!validateRegistrationForm(e, true)) {
                e.preventDefault();
            }
        });
    }

    // Receptionist registration form validation
    const registerReceptionistForm = document.getElementById('registerReceptionistForm');
    if (registerReceptionistForm) {
        registerReceptionistForm.addEventListener('submit', function (e) {
            if (!validateRegistrationForm(e, false)) {
                e.preventDefault();
            }
        });
    }

    // Patient registration form validation
    const patientForm = document.getElementById('patientForm');
    if (patientForm) {
        patientForm.addEventListener('submit', function (e) {
            const name = patientForm.querySelector('[name="name"]').value.trim();
            const age = parseInt(patientForm.querySelector('[name="age"]').value);
            const gender = patientForm.querySelector('[name="gender"]').value;
            const phone = patientForm.querySelector('[name="phone"]').value.trim();

            if (name.length < 2) {
                e.preventDefault();
                showNotification('Please enter a valid patient name.', 'danger');
                return;
            }
            if (isNaN(age) || age < 0 || age > 150) {
                e.preventDefault();
                showNotification('Please enter a valid age (0-150).', 'danger');
                return;
            }
            if (!gender) {
                e.preventDefault();
                showNotification('Please select a gender.', 'danger');
                return;
            }
            if (phone.length < 7) {
                e.preventDefault();
                showNotification('Please enter a valid phone number.', 'danger');
                return;
            }
        });
    }

    // Appointment booking form validation
    const appointmentForm = document.getElementById('appointmentForm');
    if (appointmentForm) {
        appointmentForm.addEventListener('submit', function (e) {
            const patientId = appointmentForm.querySelector('[name="patient_id"]').value;
            const doctorId = appointmentForm.querySelector('[name="doctor_id"]').value;
            const date = appointmentForm.querySelector('[name="date"]').value;

            if (!patientId) {
                e.preventDefault();
                showNotification('Please select a patient.', 'danger');
                return;
            }
            if (!doctorId) {
                e.preventDefault();
                showNotification('Please select a doctor.', 'danger');
                return;
            }
            if (!date) {
                e.preventDefault();
                showNotification('Please select a date and time.', 'danger');
                return;
            }

            // Check if the date is not in the past
            const selectedDate = new Date(date);
            const now = new Date();
            if (selectedDate < now) {
                e.preventDefault();
                showNotification('Cannot book appointments in the past.', 'danger');
                return;
            }
        });
    }

    // ========================================
    // FILE UPLOAD VALIDATION
    // ========================================
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(function (input) {
        input.addEventListener('change', function () {
            const file = this.files[0];
            if (file) {
                // Check file type
                const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png'];
                if (!allowedTypes.includes(file.type)) {
                    showNotification('Only JPG and PNG files are allowed.', 'danger');
                    this.value = '';
                    return;
                }
                // Check file size (2MB max)
                if (file.size > 2 * 1024 * 1024) {
                    showNotification('File size must be less than 2MB.', 'danger');
                    this.value = '';
                    return;
                }
            }
        });
    });

}); // End DOMContentLoaded


// ========================================
// MODAL FUNCTIONS (Global)
// ========================================

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
        document.body.style.overflow = '';
    }
}

// Close modal on overlay click
document.addEventListener('click', function (e) {
    if (e.target.classList.contains('modal-overlay') && e.target.classList.contains('active')) {
        e.target.classList.remove('active');
        document.body.style.overflow = '';
    }
});

// Close modal on Escape key
document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
        const activeModals = document.querySelectorAll('.modal-overlay.active');
        activeModals.forEach(function (modal) {
            modal.classList.remove('active');
        });
        document.body.style.overflow = '';
    }
});


// ========================================
// HELPER FUNCTIONS
// ========================================

/**
 * Validate registration forms (doctor or receptionist).
 */
function validateRegistrationForm(e, isDoctor) {
    const form = e.target;
    const username = form.querySelector('[name="username"]').value.trim();
    const email = form.querySelector('[name="email"]').value.trim();
    const password = form.querySelector('[name="password"]').value;

    if (username.length < 3) {
        showNotification('Username must be at least 3 characters.', 'danger');
        return false;
    }

    if (!isValidEmail(email)) {
        showNotification('Please enter a valid email address.', 'danger');
        return false;
    }

    if (password.length < 6) {
        showNotification('Password must be at least 6 characters.', 'danger');
        return false;
    }

    if (isDoctor) {
        const specialization = form.querySelector('[name="specialization"]').value.trim();
        const phone = form.querySelector('[name="phone"]').value.trim();

        if (specialization.length < 2) {
            showNotification('Please enter a valid specialization.', 'danger');
            return false;
        }
        if (phone.length < 7) {
            showNotification('Please enter a valid phone number.', 'danger');
            return false;
        }
    }

    return true;
}

/**
 * Simple email validation.
 */
function isValidEmail(email) {
    var re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * Show an inline form error.
 */
function showFormError(fieldId, message) {
    const field = document.getElementById(fieldId);
    if (field) {
        field.style.borderColor = '#ef4444';
        field.focus();

        // Remove existing error
        const existing = field.parentElement.querySelector('.field-error');
        if (existing) existing.remove();

        const errorEl = document.createElement('span');
        errorEl.className = 'field-error';
        errorEl.style.cssText = 'color:#ef4444;font-size:0.78rem;margin-top:4px;display:block;';
        errorEl.textContent = message;
        field.parentElement.appendChild(errorEl);

        // Clear on input
        field.addEventListener('input', function handler() {
            field.style.borderColor = '';
            const err = field.parentElement.querySelector('.field-error');
            if (err) err.remove();
            field.removeEventListener('input', handler);
        });
    }
}

/**
 * Show a temporary notification at the top of the content area.
 */
function showNotification(message, type) {
    type = type || 'info';

    var iconMap = {
        'success': 'check-circle',
        'danger': 'exclamation-circle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };

    var contentArea = document.querySelector('.content-area') || document.querySelector('.auth-card');
    if (!contentArea) return;

    var alert = document.createElement('div');
    alert.className = 'alert alert-' + type;
    alert.innerHTML =
        '<i class="fas fa-' + (iconMap[type] || 'info-circle') + '"></i> ' +
        message +
        '<button class="alert-close" onclick="this.parentElement.remove()">&times;</button>';

    contentArea.insertBefore(alert, contentArea.firstChild);

    // Auto dismiss
    setTimeout(function () {
        if (alert.parentElement) {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(function () {
                alert.remove();
            }, 300);
        }
    }, 4000);
}