from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def role_required(allowed_roles):
    """Decorator to restrict access based on user role."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please login to continue.')
                return redirect('medflare:login')
            if request.user.role not in allowed_roles:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('medflare:dashboard')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def doctor_required(view_func):
    return role_required(['doctor'])(view_func)


def patient_required(view_func):
    return role_required(['patient'])(view_func)


def receptionist_required(view_func):
    return role_required(['receptionist'])(view_func)


def pharmacist_required(view_func):
    return role_required(['pharmacist'])(view_func)


def officer_required(view_func):
    return role_required(['health_officer'])(view_func)
