from django.contrib.messages import get_messages
from django.test import TestCase, Client
from django.urls import reverse
from .models import User, Company, CompanyMembershipRequest, CompanyRegistrationRequest


class CompanyManagementTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="itadmin",
            email="admin@corp.com",
            password="adminpassword123",
            role=User.ROLE_ADMIN,
        )
        self.employee = User.objects.create_user(
            username="emp1",
            email="emp1@corp.com",
            password="emppassword123",
            role=User.ROLE_EMPLOYEE,
        )
        self.admin_client = Client()
        self.admin_client.force_login(self.admin)

        self.employee_client = Client()
        self.employee_client.force_login(self.employee)

    def test_company_admin_registration_waits_for_system_approval(self):
        url = reverse("accounts:company_registration_request")
        data = {
            "company_name": "Acme Technologies",
            "address": "123 Tech Blvd, Suite 400",
        }
        response = self.admin_client.post(url, data)
        self.assertRedirects(response, reverse("accounts:admin_dashboard"))
        registration = CompanyRegistrationRequest.objects.get(user=self.admin)
        self.assertEqual(registration.company_name, "Acme Technologies")
        self.assertEqual(registration.status, CompanyRegistrationRequest.STATUS_PENDING)
        self.assertFalse(Company.objects.filter(name="Acme Technologies").exists())
        self.admin.refresh_from_db()
        self.assertIsNone(self.admin.company)

    def test_admin_can_regenerate_company_code(self):
        company = Company.objects.create(
            name="Alpha Corp",
            address="456 Silicon Rd",
            code="CMP-ORIGINAL",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()

        url = reverse("accounts:company_regenerate_code")
        response = self.admin_client.post(url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertTrue(json_data["success"])
        self.assertNotEqual(json_data["code"], "CMP-ORIGINAL")

        company.refresh_from_db()
        self.assertEqual(company.code, json_data["code"])

    def test_employee_can_join_company_by_code(self):
        company = Company.objects.create(
            name="Beta Ltd",
            address="789 Market St",
            code="CMP-BETAX1",
            admin=self.admin,
        )
        join_url = reverse("accounts:employee_join_company")
        response = self.employee_client.post(join_url, {"company_code": "CMP-BETAX1"})
        self.assertRedirects(response, join_url)

        membership_req = CompanyMembershipRequest.objects.filter(
            company=company, user=self.employee, request_type=CompanyMembershipRequest.TYPE_JOIN
        ).first()
        self.assertIsNotNone(membership_req)
        self.assertEqual(membership_req.status, CompanyMembershipRequest.STATUS_PENDING)

    def test_invalid_company_code_rejected_with_error(self):
        join_url = reverse("accounts:employee_join_company")
        response = self.employee_client.post(
            join_url,
            {"company_code": "NONEXISTENT-CODE"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 400)
        json_data = response.json()
        self.assertFalse(json_data["success"])

    def test_admin_can_accept_join_request(self):
        company = Company.objects.create(
            name="Gamma Inc",
            address="100 Innovation Way",
            code="CMP-GAMMA",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()

        req = CompanyMembershipRequest.objects.create(
            company=company,
            user=self.employee,
            request_type=CompanyMembershipRequest.TYPE_JOIN,
            status=CompanyMembershipRequest.STATUS_PENDING,
        )

        review_url = reverse("accounts:company_request_review", kwargs={"pk": req.pk, "action": "accept"})
        response = self.admin_client.post(review_url)
        self.assertRedirects(response, reverse("accounts:company_manage"))

        req.refresh_from_db()
        self.assertEqual(req.status, CompanyMembershipRequest.STATUS_APPROVED)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.company, company)

    def test_admin_can_reject_join_request(self):
        company = Company.objects.create(
            name="Delta Inc",
            address="200 Broadway",
            code="CMP-DELTA",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()

        req = CompanyMembershipRequest.objects.create(
            company=company,
            user=self.employee,
            request_type=CompanyMembershipRequest.TYPE_JOIN,
            status=CompanyMembershipRequest.STATUS_PENDING,
        )

        review_url = reverse("accounts:company_request_review", kwargs={"pk": req.pk, "action": "reject"})
        response = self.admin_client.post(review_url)
        self.assertRedirects(response, reverse("accounts:company_manage"))

        req.refresh_from_db()
        self.assertEqual(req.status, CompanyMembershipRequest.STATUS_REJECTED)
        self.employee.refresh_from_db()
        self.assertIsNone(self.employee.company)

    def test_employee_can_request_leave_and_admin_approves(self):
        company = Company.objects.create(
            name="Epsilon Global",
            address="500 5th Ave",
            code="CMP-EPSILON",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()

        self.employee.company = company
        self.employee.save()

        leave_url = reverse("accounts:employee_leave_company")
        response = self.employee_client.post(leave_url)
        self.assertRedirects(response, reverse("accounts:employee_join_company"))

        leave_req = CompanyMembershipRequest.objects.filter(
            company=company,
            user=self.employee,
            request_type=CompanyMembershipRequest.TYPE_LEAVE,
            status=CompanyMembershipRequest.STATUS_PENDING,
        ).first()
        self.assertIsNotNone(leave_req)

        review_url = reverse("accounts:company_request_review", kwargs={"pk": leave_req.pk, "action": "accept"})
        response = self.admin_client.post(review_url)
        self.assertRedirects(response, reverse("accounts:company_manage"))

        leave_req.refresh_from_db()
        self.assertEqual(leave_req.status, CompanyMembershipRequest.STATUS_APPROVED)
        self.employee.refresh_from_db()
        self.assertIsNone(self.employee.company)

    def test_employee_leave_request_rejected_by_admin(self):
        company = Company.objects.create(
            name="Zeta Logistics",
            address="600 Harbor Way",
            code="CMP-ZETA",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()

        self.employee.company = company
        self.employee.save()

        leave_req = CompanyMembershipRequest.objects.create(
            company=company,
            user=self.employee,
            request_type=CompanyMembershipRequest.TYPE_LEAVE,
            status=CompanyMembershipRequest.STATUS_PENDING,
        )

        review_url = reverse("accounts:company_request_review", kwargs={"pk": leave_req.pk, "action": "reject"})
        response = self.admin_client.post(review_url)
        self.assertRedirects(response, reverse("accounts:company_manage"))

        leave_req.refresh_from_db()
        self.assertEqual(leave_req.status, CompanyMembershipRequest.STATUS_REJECTED)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.company, company)

    def test_admin_accept_join_request_ajax_returns_member_data(self):
        company = Company.objects.create(
            name="Theta Tech",
            address="700 Innovation Loop",
            code="CMP-THETA",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()

        req = CompanyMembershipRequest.objects.create(
            company=company,
            user=self.employee,
            request_type=CompanyMembershipRequest.TYPE_JOIN,
            status=CompanyMembershipRequest.STATUS_PENDING,
        )

        review_url = reverse("accounts:company_request_review", kwargs={"pk": req.pk, "action": "accept"})
        response = self.admin_client.post(review_url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertTrue(json_data["success"])
        self.assertEqual(json_data["request_type"], "join")
        self.assertIn("member", json_data)
        self.assertEqual(json_data["member"]["username"], self.employee.username)
        self.assertEqual(json_data["member"]["id"], self.employee.pk)

    def test_admin_can_add_member_directly(self):
        company = Company.objects.create(
            name="Omega Labs",
            address="800 Discovery Blvd",
            code="CMP-OMEGA",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()

        add_url = reverse("accounts:company_add_member")
        response = self.admin_client.post(
            add_url,
            {"identifier": self.employee.username},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertTrue(json_data["success"])
        self.assertEqual(json_data["member"]["username"], self.employee.username)

        self.employee.refresh_from_db()
        self.assertEqual(self.employee.company, company)

    def test_admin_can_remove_member(self):
        company = Company.objects.create(
            name="Sigma Systems",
            address="900 Enterprise Dr",
            code="CMP-SIGMA",
            admin=self.admin,
        )
        self.admin.company = company
        self.admin.save()
        self.employee.company = company
        self.employee.save()

        remove_url = reverse("accounts:company_remove_member", kwargs={"pk": self.employee.pk})
        response = self.admin_client.post(remove_url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertTrue(json_data["success"])

        self.employee.refresh_from_db()
        self.assertIsNone(self.employee.company)

    def test_csrf_failure_view(self):
        from accounts.views import csrf_failure_view
        from django.test import RequestFactory
        factory = RequestFactory()
        request = factory.post("/accounts/company/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        response = csrf_failure_view(request, reason="CSRF token from POST incorrect.")
        self.assertEqual(response.status_code, 403)
        import json
        data = json.loads(response.content.decode("utf-8"))
        self.assertTrue(data["csrf_failed"])
        self.assertTrue(len(data["csrf_token"]) > 0)


class StandardFeatureRegressionTests(TestCase):
    """Project Development 1 standard features must keep working under hardening."""

    def setUp(self):
        self.employee = User.objects.create_user(
            username="emp_regress",
            email="emp_regress@example.com",
            password="AssetTrack123!",
            role=User.ROLE_EMPLOYEE,
        )
        self.admin = User.objects.create_user(
            username="admin_regress",
            email="admin_regress@example.com",
            password="AssetTrack123!",
            role=User.ROLE_ADMIN,
        )
        self.client = Client()

    def flash_messages(self, response):
        return [m.message for m in get_messages(response.wsgi_request)]

    def test_register_valid_input_creates_employee_account(self):
        before = User.objects.count()
        response = self.client.post(reverse("accounts:register"), {
            "username": "new_employee",
            "first_name": "New",
            "last_name": "Employee",
            "email": "new_employee@example.com",
            "role": User.ROLE_EMPLOYEE,
            "password1": "AssetTrack123!",
            "password2": "AssetTrack123!",
        })
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertEqual(User.objects.count(), before + 1)
        user = User.objects.get(username="new_employee")
        self.assertEqual(user.role, User.ROLE_EMPLOYEE)
        messages = self.flash_messages(response)
        self.assertTrue(any("Account created successfully" in m for m in messages), messages)

    def test_register_rejects_duplicate_username(self):
        User.objects.create_user(username="dup", email="dup@example.com", password="AssetTrack123!")
        before = User.objects.count()
        response = self.client.post(reverse("accounts:register"), {
            "username": "dup", "first_name": "Dup", "last_name": "User",
            "email": "dup2@example.com", "password1": "AssetTrack123!", "password2": "AssetTrack123!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("This username is already taken.", response.context["form"].errors["username"])
        self.assertEqual(User.objects.count(), before)

    def test_register_rejects_duplicate_email(self):
        User.objects.create_user(username="dup_a", email="shared@example.com", password="AssetTrack123!")
        response = self.client.post(reverse("accounts:register"), {
            "username": "dup_b", "first_name": "Dup", "last_name": "User",
            "email": "SHARED@example.com", "password1": "AssetTrack123!", "password2": "AssetTrack123!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("An account with this email already exists.", response.context["form"].errors["email"])

    def test_login_valid_credentials_sets_session(self):
        response = self.client.post(reverse("accounts:login"), {
            "username": "emp_regress", "password": "AssetTrack123!",
        }, follow=True)
        self.assertRedirects(response, reverse("accounts:employee_dashboard"))
        self.assertEqual(self.client.session["_auth_user_id"], str(self.employee.pk))

    def test_login_invalid_credentials_rejected(self):
        response = self.client.post(reverse("accounts:login"), {
            "username": "emp_regress", "password": "WrongPassword!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(self.client.session.get("_auth_user_id"))
        self.assertIn("Invalid username or password.", self.flash_messages(response))

    def test_logout_post_logs_out_and_redirects(self):
        self.client.force_login(self.employee)
        self.assertEqual(self.client.session.get("_auth_user_id"), str(self.employee.pk))
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertIsNone(self.client.session.get("_auth_user_id"))
        self.assertIn("You have been logged out.", self.flash_messages(response))

    def test_logout_get_is_safe_and_does_not_logout(self):
        self.client.force_login(self.employee)
        response = self.client.get(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"), fetch_redirect_response=False)
        self.assertEqual(self.client.session.get("_auth_user_id"), str(self.employee.pk))

    def test_profile_view_requires_login(self):
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("accounts:login")))

    def test_profile_edit_updates_own_record_only(self):
        self.client.force_login(self.employee)
        response = self.client.post(reverse("accounts:profile_edit"), {
            "first_name": "Updated",
            "last_name": "Name",
            "email": "emp_regress@example.com",
            "contact_number": "+639170000000",
        })
        self.assertRedirects(response, reverse("accounts:profile"))
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.first_name, "Updated")
        self.assertIn("Profile updated.", self.flash_messages(response))

    def test_profile_edit_cannot_take_another_users_email(self):
        self.client.force_login(self.employee)
        response = self.client.post(reverse("accounts:profile_edit"), {
            "first_name": "Updated",
            "last_name": "Name",
            "email": self.admin.email,
            "contact_number": "",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("An account with this email already exists.", response.context["form"].errors["email"])

    def test_role_scoped_dashboards_block_wrong_role(self):
        self.client.force_login(self.employee)
        self.assertEqual(self.client.get(reverse("accounts:admin_dashboard")).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("accounts:employee_dashboard")).status_code, 403)
