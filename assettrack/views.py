from django.shortcuts import render


def page_not_found(request, exception=None):
    """Custom 404 page: never leak Django's technical debug detail."""
    return render(request, "404.html", status=404)


def server_error(request):
    """Custom 500 page: shown only when DEBUG is False (.env controlled)."""
    return render(request, "500.html", status=500)


def permission_denied(request, exception=None):
    """Custom 403 page: role-based access denial."""
    return render(request, "403.html", status=403)
