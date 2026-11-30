from django.contrib.admin import AdminSite
from django.urls import path

from . import admin_views


class AssetTrackAdminSite(AdminSite):
    """Platform administration rendered in the AssetTrack application shell."""

    site_title = "AssetTrack Administration"
    site_header = "AssetTrack Admin"
    index_title = "Administration"
    site_url = "/accounts/dashboard/"
    enable_nav_sidebar = False

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("", self.admin_view(admin_views.dashboard), name="index"),
            path("companies/", self.admin_view(admin_views.companies), name="companies"),
            path("companies/<int:company_id>/toggle/", self.admin_view(admin_views.toggle_company), name="toggle_company"),
            path("companies/<int:company_id>/delete/", self.admin_view(admin_views.delete_company), name="delete_company"),
            path("company-requests/<int:registration_id>/<str:decision>/", self.admin_view(admin_views.review_company_registration), name="review_company_registration"),
            path("users/", self.admin_view(admin_views.users), name="users"),
            path("users/system-admins/", self.admin_view(admin_views.system_admins), name="system_admins"),
            path("users/unassigned/", self.admin_view(admin_views.unassigned_users), name="unassigned_users"),
            path("users/company/<int:company_id>/", self.admin_view(admin_views.company_users), name="company_users"),
            path("users/<int:user_id>/role/", self.admin_view(admin_views.change_user_role), name="change_user_role"),
            path("users/<int:user_id>/delete/", self.admin_view(admin_views.delete_user), name="delete_user"),
        ]
        return custom_urls + urls


assettrack_admin = AssetTrackAdminSite(name="admin")
