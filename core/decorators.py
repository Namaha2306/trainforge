# ============================================================
# TrainForge — Custom Decorators
# ============================================================
# These decorators enforce role-based access control (Rubric 2.2)
# They work on top of Django's built-in @login_required
# Usage: stack them like this:
#   @login_required
#   @trainer_required
#   def my_view(request): ...
# ============================================================

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """
    Generic decorator that checks if the logged-in user
    has one of the specified roles.
    Returns 403 if the role does not match.
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.role not in roles:
                messages.error(request, 'You do not have permission to access this page.')
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def trainer_required(view_func):
    """
    Shortcut decorator — only trainers can access this view.
    Use this on all trainer-facing views.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role not in ['trainer', 'admin']:
            messages.error(request, 'This page is for trainers only.')
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """
    Shortcut decorator — only admins can access this view.
    Use this on subscription management and user management views.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'admin':
            messages.error(request, 'This page is for administrators only.')
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper
