"""
Role-based access control decorators for the Grievance Portal.
Usage:
    @citizen_required
    @official_required
    @admin_required
"""
from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.utils.translation import gettext as _


def citizen_required(view_func):
    """Allow only authenticated CITIZEN users."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if getattr(request.user, 'role', None) == 'CITIZEN':
            return view_func(request, *args, **kwargs)
        messages.error(request, _('This area is for citizens only.'))
        return _smart_redirect(request)
    return wrapper


def official_required(view_func):
    """Allow only authenticated OFFICIAL users who have a department."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        user = request.user
        if getattr(user, 'role', None) == 'OFFICIAL' and getattr(user, 'department', None):
            return view_func(request, *args, **kwargs)
        messages.error(request, _('This area is for department officials only.'))
        return _smart_redirect(request)
    return wrapper


def admin_required(view_func):
    """Allow only ADMIN users or Django superusers."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        user = request.user
        if getattr(user, 'role', None) == 'ADMIN' or user.is_superuser:
            return view_func(request, *args, **kwargs)
        messages.error(request, _('This area is for administrators only.'))
        return _smart_redirect(request)
    return wrapper


def _smart_redirect(request):
    """Redirect authenticated users to their correct dashboard."""
    user = request.user
    role = getattr(user, 'role', None)
    if role == 'OFFICIAL':
        return redirect('department_dashboard')
    if role == 'ADMIN' or user.is_superuser:
        return redirect('admin_analytics')
    return redirect('citizen_dashboard')
