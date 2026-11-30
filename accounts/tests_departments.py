from django.test import TestCase
from django.urls import reverse

from .models import User


class DepartmentRemovalTests(TestCase):
    def test_registration_and_profile_forms_have_no_department_field(self):
        from accounts.forms import RegistrationForm, ProfileForm

        self.assertNotIn("department", RegistrationForm().fields)
        self.assertNotIn("department", ProfileForm().fields)

    def test_departments_url_is_removed(self):
        response = self.client.get("/assets/departments/")
        self.assertEqual(response.status_code, 404)
