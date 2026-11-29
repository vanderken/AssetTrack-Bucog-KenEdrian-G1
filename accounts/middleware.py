from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect


class DisabledCompanyMiddleware:
    """Sign out tenant users as soon as their company has been disabled."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user and user.is_authenticated and not user.is_superuser:
            company = user.company or user.administered_companies.first()
            exempt_paths = {"/accounts/login/", "/accounts/logout/"}
            if company and not company.is_active and request.path not in exempt_paths:
                logout(request)
                messages.error(
                    request,
                    "This company has been disabled. Please contact the system administrator.",
                )
                return redirect("accounts:login")
        return self.get_response(request)
