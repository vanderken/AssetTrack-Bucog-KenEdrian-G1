from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0009_alter_user_role"),
        ("assets", "0014_checkout_return_requested_and_more"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="user",
            name="department",
        ),
    ]
