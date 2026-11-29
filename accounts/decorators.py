from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Allow only tenant users with one of the given roles.

    Platform superusers belong in /admin/ and must never reach tenant views.
    """

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(request, *args, **kwargs):
            if request.user.is_superuser:
                raise PermissionDenied(
                    "Platform administrators must use the administration console."
                )
            if request.user.role not in roles:
                raise PermissionDenied
            if "admin" in roles:
                has_company = request.user.company_id or request.user.administered_companies.exists()
                allowed = {"admin_dashboard", "company_registration_request"}
                if not has_company and view_func.__name__ not in allowed:
                    from django.shortcuts import redirect
                    return redirect("accounts:admin_dashboard")
            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator
