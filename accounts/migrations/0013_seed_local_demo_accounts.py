"""Seed the documented demo accounts in a fresh local SQLite database."""

import sys

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import migrations


DEMO_PASSWORD = "AssetTrack123!"


def seed_demo_accounts(apps, schema_editor):
    # Live/Supabase databases keep their existing users untouched, and the
    # isolated test runner does not need seeded data.
    if not getattr(settings, "LOCAL_SETUP", False) or "test" in sys.argv:
        return

    Company = apps.get_model("accounts", "Company")
    User = apps.get_model("accounts", "User")

    company = Company.objects.filter(code__iexact="KMB").first()
    if company is None:
        company = Company.objects.create(
            code="KMB",
            name="KMB",
            is_active=True,
        )

    demo_users = [
        ("admin_pd2", "IT", "Admin", "admin"),
        ("employee_pd2", "Employee", "User", "employee"),
    ]
    for username, first_name, last_name, role in demo_users:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": f"{username}@example.com",
                "first_name": first_name,
                "last_name": last_name,
                "role": role,
                "company": company,
                "password": make_password(DEMO_PASSWORD),
            },
        )
        if not created and user.company_id is None:
            user.company = company
            user.save(update_fields=["company"])


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0012_alter_user_managers"),
    ]

    operations = [
        migrations.RunPython(seed_demo_accounts, migrations.RunPython.noop),
    ]
