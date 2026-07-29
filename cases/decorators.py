from django.shortcuts import redirect
from functools import wraps


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if (
            request.user.is_superuser
            or request.user.groups.filter(name="Admin").exists()
        ):
            return view_func(request, *args, **kwargs)
        return redirect("home")
    return wrapper


def clerk_or_admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if (
            request.user.is_superuser
            or request.user.groups.filter(name="Admin").exists()
            or request.user.groups.filter(name="Clerk").exists()
        ):
            return view_func(request, *args, **kwargs)
        return redirect("home")
    return wrapper