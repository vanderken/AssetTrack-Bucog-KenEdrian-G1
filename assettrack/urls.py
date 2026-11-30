from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path, re_path
from django.views.generic import RedirectView

from .admin_site import assettrack_admin
from .views import page_not_found, server_error, permission_denied

handler403 = "assettrack.views.permission_denied"
handler404 = "assettrack.views.page_not_found"
handler500 = "assettrack.views.server_error"

urlpatterns = [
    path("admin/", assettrack_admin.urls),
    path("admin", RedirectView.as_view(pattern_name="admin:index", permanent=False)),
    path("accounts/", include("accounts.urls")),
    path("assets/", include("assets.urls")),
    path("", RedirectView.as_view(pattern_name="accounts:login", permanent=False)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

urlpatterns += [re_path(r"^.*$", page_not_found)]
