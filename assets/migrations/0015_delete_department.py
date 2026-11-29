from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0010_remove_user_department"),
        ("assets", "0014_checkout_return_requested_and_more"),
    ]

    operations = [
        migrations.DeleteModel(name="Department"),
    ]
