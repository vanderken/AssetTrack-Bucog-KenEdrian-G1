import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse

logger = logging.getLogger(__name__)


class AdminAccessMiddleware:
    """Send non-developer users back to login when they open admin URLs."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        is_admin_path = path == "/admin" or path.startswith("/admin/")
        user = getattr(request, "user", None)
        if (
            is_admin_path
            and user
            and user.is_authenticated
            and not (user.is_staff and user.is_superuser)
        ):
            logout(request)
            messages.warning(
                request,
                "Log in with a developer account to access administration.",
            )
            return redirect(reverse("accounts:login") + "?next=/admin/")
        return self.get_response(request)


class Custom404Middleware:
    """Render the branded 404 page even while DEBUG is enabled."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if isinstance(exception, Http404):
            return render(request, "404.html", status=404)
        return None


class Custom500Middleware:
    """Hide technical 500 tracebacks while DEBUG is enabled."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if not settings.DEBUG:
            return None
        if isinstance(exception, (Http404, PermissionDenied)):
            return None
        logger.exception("Unhandled server error on %s", request.path, exc_info=exception)
        return render(request, "500.html", status=500)
