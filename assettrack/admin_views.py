from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import Company, CompanyRegistrationRequest
from assets.models import Checkout

User = get_user_model()


def developer_required(view):
    def wrapped(request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied("Developer access is required for platform administration.")
        return view(request, *args, **kwargs)
    return staff_member_required(wrapped)


@developer_required
def dashboard(request):
    return render(request, "admin/index.html", {
        "company_count": Company.objects.count(),
        "user_count": User.objects.filter(is_superuser=False).count(),
        "pending_company_request_count": CompanyRegistrationRequest.objects.filter(
            status=CompanyRegistrationRequest.STATUS_PENDING
        ).count(),
    })


@developer_required
def companies(request):
    return render(request, "admin/companies.html", {
        "companies": Company.objects.all().select_related("admin").order_by("name"),
        "registration_requests": CompanyRegistrationRequest.objects.filter(
            status=CompanyRegistrationRequest.STATUS_PENDING
        ).select_related("user"),
    })


@developer_required
@require_POST
def toggle_company(request, company_id):
    company = get_object_or_404(Company, pk=company_id)
    company.is_active = not company.is_active
    company.save(update_fields=["is_active", "updated_at"])
    messages.success(request, f"{company.name} is now {'active' if company.is_active else 'disabled'}.")
    return redirect("admin:companies")


@developer_required
@require_POST
def delete_company(request, company_id):
    company = get_object_or_404(Company, pk=company_id)
    name = company.name
    with transaction.atomic():
        Checkout.objects.filter(company=company).delete()
        User.objects.filter(company=company).delete()
        company.delete()
    messages.success(request, f"{name} and its employees were deleted.")
    return redirect("admin:companies")


@developer_required
def users(request):
    return render(request, "admin/users.html", {
        "companies": Company.objects.all().order_by("name"),
        "company": None,
        "system_admin_count": User.objects.filter(is_superuser=True).count(),
    })


@developer_required
def system_admins(request):
    return render(request, "admin/users.html", {
        "companies": Company.objects.none(),
        "company": None,
        "system_admins_page": True,
        "members": User.objects.filter(is_superuser=True).order_by(
            "first_name", "last_name", "username"
        ),
    })


@developer_required
def unassigned_users(request):
    return render(request, "admin/users.html", {
        "companies": Company.objects.all().order_by("name"),
        "company": None,
        "unassigned": True,
        "members": User.objects.filter(company__isnull=True, is_superuser=False).order_by(
            "first_name", "last_name", "username"
        ),
    })


@developer_required
def company_users(request, company_id):
    company = get_object_or_404(Company, pk=company_id)
    return render(request, "admin/users.html", {
        "companies": Company.objects.all().order_by("name"),
        "company": company,
        "members": User.objects.filter(company=company).order_by("first_name", "last_name", "username"),
    })


@developer_required
@require_POST
def change_user_role(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    role = request.POST.get("role")
    if role not in {User.ROLE_ADMIN, User.ROLE_EMPLOYEE}:
        messages.error(request, "Choose a valid role.")
    elif target.is_superuser:
        messages.error(request, "The developer account role cannot be changed here.")
    else:
        target.role = role
        target.save(update_fields=["role"])
        messages.success(request, f"Updated {target.username}'s role to {target.get_role_display()}.")
    return redirect("admin:company_users", company_id=target.company_id) if target.company_id else redirect("admin:users")


@developer_required
@require_POST
def delete_user(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    company_id, username = target.company_id, target.username
    if target.is_superuser:
        messages.error(request, "The developer account cannot be deleted here.")
    else:
        Checkout.objects.filter(employee=target).delete()
        Company.objects.filter(admin=target).update(admin=None)
        target.delete()
        messages.success(request, f"Deleted user {username}.")
    return redirect("admin:company_users", company_id=company_id) if company_id else redirect("admin:users")


@developer_required
@require_POST
def review_company_registration(request, registration_id, decision):
    registration = get_object_or_404(
        CompanyRegistrationRequest, pk=registration_id,
        status=CompanyRegistrationRequest.STATUS_PENDING,
    )
    if decision == "approve":
        with transaction.atomic():
            company = Company.objects.create(
                name=registration.company_name,
                address=registration.address,
                admin=registration.user,
            )
            registration.user.company = company
            registration.user.save(update_fields=["company"])
            registration.status = CompanyRegistrationRequest.STATUS_APPROVED
            registration.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Approved {company.name}. Its owner can now use company features.")
    elif decision == "reject":
        registration.status = CompanyRegistrationRequest.STATUS_REJECTED
        registration.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Declined the registration request for {registration.company_name}.")
    else:
        messages.error(request, "Invalid company registration decision.")
    return redirect("admin:companies")



