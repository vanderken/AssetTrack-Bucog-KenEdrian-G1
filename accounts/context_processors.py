from assets.models import Checkout
from .models import CompanyMembershipRequest


def admin_notification_counts(request):
    counts = {"company_requests": 0, "checkout_requests": 0, "return_requests": 0}
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated or user.is_superuser or user.role != "admin":
        return {"admin_notification_counts": counts}
    company = user.company or user.administered_companies.first()
    if not company:
        return {"admin_notification_counts": counts}
    counts["company_requests"] = CompanyMembershipRequest.objects.filter(
        company=company, status=CompanyMembershipRequest.STATUS_PENDING
    ).count()
    counts["checkout_requests"] = Checkout.objects.filter(
        company=company, status=Checkout.STATUS_PENDING
    ).count()
    counts["return_requests"] = Checkout.objects.filter(
        company=company, status=Checkout.STATUS_ACTIVE, return_requested=True
    ).count()
    return {"admin_notification_counts": counts}
