from django.shortcuts import render


def page_not_found(request, exception):
    """Custom 404 page: never leak Django's technical debug detail."""
    return render(request, "404.html", status=404)


def server_error(request):
    """Custom 500 page: shown only when DEBUG is False (.env controlled)."""
    return render(request, "500.html", status=500)
