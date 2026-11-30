from django.db import migrations


def promote_superuser_roles(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.filter(is_superuser=True).exclude(role="admin").update(role="admin")


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0010_remove_user_department"),
    ]

    operations = [
        migrations.RunPython(promote_superuser_roles, migrations.RunPython.noop),
    ]
