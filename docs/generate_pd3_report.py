import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = docx.Document('docs/PD3-Hardening-Report-Template.docx')

def set_run_font(run, name='Calibri', size_pt=10, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color

def set_cell(cell, text, bold=False, italic=False, size_pt=9.5, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    set_run_font(run, size_pt=size_pt, bold=bold, italic=italic)

# Clear instructions note in P3
for p in doc.paragraphs:
    if 'How to use this template' in p.text:
        p.text = ''
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

# Table 0: Project Information
t0 = doc.tables[0]
info_data = [
    ('System Name', 'AssetTrack'),
    ('Student Name', 'Bucog, Ken Edrian'),
    ('Section', 'G1'),
    ('Increment', 'Project Development 3 – Hardening of Core Features'),
    ('Core Feature Hardened', 'Equipment Borrowing Lifecycle'),
    ('GitHub Repository', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1'),
    ('Date Submitted', '11/28/2026'),
]
for idx, (lbl, val) in enumerate(info_data):
    set_cell(t0.rows[idx].cells[0], lbl, bold=True)
    set_cell(t0.rows[idx].cells[1], val)

# Table 1: PD2 Issues Resolved
t1 = doc.tables[1]
while len(t1.rows) > 1:
    t1._tbl.remove(t1.rows[-1]._tr)

pd2_issues = [
    ('ISS-01', 'Self-checkout button is hidden when the setting is disabled (direct URL returns 403).', 'Enforced at view level (PermissionDenied / 403) and conditionally hidden in template via SystemSettings singleton; covered by role-scoping tests.', 'Fixed', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/25'),
    ('ISS-02', 'Uploaded media is stored locally under media/ directory.', 'Enforced 5 MB size validation and image sanitization in MaintenanceLogForm; cloud storage planned for deployment increment.', 'Open', 'N/A (tracked for deployment)'),
    ('ISS-03', 'Checkout double-fulfilment race condition when concurrently approving same pending request.', 'Locked request with select_for_update() inside transaction.atomic() during device creation; rejects non-pending state.', 'Fixed', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/31'),
]
for row_data in pd2_issues:
    row = t1.add_row()
    for c_idx, val in enumerate(row_data):
        set_cell(row.cells[c_idx], val, bold=(c_idx==0))

# Table 2: 2.1 Validation and Error Handling
t2 = doc.tables[2]
val_checklist = [
    ('Server-side validation on every core feature form (not only HTML required)', 'Done', 'assets/forms.py: clean() methods on DeviceForm, CheckoutRequestForm, CheckoutAssignForm, MaintenanceLogForm'),
    ('Business rules enforced (e.g., no double booking, no negative stock)', 'Done', 'assets/forms.py:220-224 (no double booking on device); assets/views.py:353-365 (atomic state verification); clean_due_date (no past dates)'),
    ('Clear success and error messages for every action', 'Done', 'assets/views.py & accounts/views.py: messages.success() and messages.error() with inline field errors rendered on forms'),
    ('Custom 404 and 500 error pages (no Django debug pages)', 'Done', 'templates/404.html, templates/500.html, templates/403.html; assettrack/views.py: page_not_found, server_error, permission_denied'),
    ('Invalid URLs and IDs do not crash the system (get_object_or_404)', 'Done', 'assets/views.py: get_object_or_404(Device, pk=pk, company=admin_company) across all detail routes; tested in ErrorPageTests'),
]
for idx, (item, status, evid) in enumerate(val_checklist, 1):
    set_cell(t2.rows[idx].cells[0], item)
    set_cell(t2.rows[idx].cells[1], status, bold=True)
    set_cell(t2.rows[idx].cells[2], evid)

# Table 3: 2.2 Security and Access Control
t3 = doc.tables[3]
sec_checklist = [
    ('Every core feature view requires login', 'Done', 'assets/views.py: @role_required decorator wraps @login_required on all 16 views; tested in test_core_feature_views_require_login'),
    ('Role checks on every view, not only hidden buttons', 'Done', 'accounts/decorators.py: role_required checks request.user.role and raises PermissionDenied (403); tested in test_employee_cannot_access_admin_device_views'),
    ('Users cannot open or edit another user\'s record by changing the ID in the URL', 'Done', 'assets/views.py: get_object_or_404 filters by company=admin_company (returns 404); employee dashboard filters strictly by employee=request.user'),
    ('CSRF token on every POST form', 'Done', '{% csrf_token %} present on every POST form; accounts/views.py: csrf_failure_view handles token refresh; tested in CompanyManagementTests'),
    ('Data-changing actions (delete, update) use POST only, never GET', 'Done', 'device_delete, checkout_return, checkout_approve, checkout_reject, maintenance_resolve, logout_view mutate only on POST; GET is safe'),
    ('No raw SQL built from user input; no |safe on user input', 'Done', 'Django ORM used exclusively; 0 occurrences of .raw(), cursor.execute(), or |safe on user variables'),
    ('Secrets in .env only; DEBUG controlled by .env', 'Done', 'assettrack/settings.py loads DJANGO_DEBUG and DJANGO_SECRET_KEY from .env; .env is gitignored and excluded from repository'),
]
for idx, (item, status, evid) in enumerate(sec_checklist, 1):
    set_cell(t3.rows[idx].cells[0], item)
    set_cell(t3.rows[idx].cells[1], status, bold=True)
    set_cell(t3.rows[idx].cells[2], evid)

# Table 4: 2.3 Data Integrity and Database
t4 = doc.tables[4]
data_checklist = [
    ('Model constraints set (unique, null/blank, choices, validators)', 'Done', 'assets/models.py: Device.asset_tag unique=True; serial_number unique/null; CheckConstraints on status, condition, and overdue_days'),
    ('Correct on_delete behavior for every ForeignKey (CASCADE / PROTECT / SET_NULL)', 'Done', 'assets/models.py: Category and Device on Checkout use models.PROTECT; audit user FKs use SET_NULL; Company uses CASCADE'),
    ('Multi-step saves wrapped in transaction.atomic()', 'Done', 'assets/views.py: lines 112-133 (device fulfilment), lines 351-373 (approval), lines 482-500 (return), lines 587-601 (maintenance)'),
    ('Duplicate form submissions prevented (redirect after POST)', 'Done', 'Post/Redirect/Get pattern applied across all form views (redirect to device_list, checkout_requests, active_checkouts)'),
    ('List pages use select_related / prefetch_related where needed', 'Done', 'assets/views.py:57 device_list uses select_related("category").prefetch_related(active_checkouts_prefetch); active_checkouts uses select_related'),
    ('Delete actions ask for confirmation', 'Done', 'device_delete renders templates/assets/device_confirm_delete.html on GET, deletes on POST; category_delete renders confirm template'),
]
for idx, (item, status, evid) in enumerate(data_checklist, 1):
    set_cell(t4.rows[idx].cells[0], item)
    set_cell(t4.rows[idx].cells[1], status, bold=True)
    set_cell(t4.rows[idx].cells[2], evid)

# Section 3: Automated Tests Paragraphs
for p in doc.paragraphs:
    if 'Test file location:' in p.text:
        p.text = 'Test file location: assets/tests.py, accounts/tests.py'
        set_run_font(p.runs[0], bold=True)
    elif 'Test run result:' in p.text:
        p.text = 'Test run result: Ran 148 tests in 97.105s ... OK (148/148 tests passing)'
        set_run_font(p.runs[0], bold=True)
    elif '[Screenshot – test output]' in p.text:
        p.text = ''
        run = p.add_run()
        run.add_picture('docs/screenshots/screenshot_test_output.png', width=Inches(6.0))

# Table 5: Automated Tests Table
t5 = doc.tables[5]
while len(t5.rows) > 1:
    t5._tbl.remove(t5.rows[-1]._tr)

tests_data = [
    ('1', 'test_device_create_valid_input_creates_device', 'Valid input creates device record and associates company and creator.', 'Device saved in database, redirect to device list with success message.', 'Pass'),
    ('2', 'test_device_create_rejects_duplicate_asset_tag', 'Submitting duplicate asset tag is rejected by form validation.', 'Form validation error displayed on asset tag field; no duplicate record created.', 'Pass'),
    ('3', 'test_device_form_rejects_invalid_status_choice', 'Submitting unlisted status string is rejected by form.', 'Form validation error on status field; submission rejected.', 'Pass'),
    ('4', 'test_core_feature_views_require_login', 'Anonymous requests to core feature endpoints are intercepted.', 'HTTP 302 redirect to accounts:login URL.', 'Pass'),
    ('5', 'test_employee_cannot_access_admin_device_views', 'Employee role attempting to access admin inventory views is blocked.', 'HTTP 403 PermissionDenied error page rendered.', 'Pass'),
    ('6', 'test_admin_cannot_access_another_company_device_by_id', 'Admin attempting to view, edit, or delete another company\'s device by ID.', 'HTTP 404 Not Found returned; target record unaltered.', 'Pass'),
    ('7', 'test_employee_cannot_see_other_user_checkouts_on_dashboard', 'Employee dashboard scopes loan list strictly to logged-in user.', 'HTTP 200 OK; other employees\' active checkouts are hidden.', 'Pass'),
    ('8', 'test_assign_prevents_double_booking_of_a_device', 'Assigning a device that already has an active loan is rejected.', 'Form error shown: "That device already has an active checkout."', 'Pass'),
    ('9', 'test_return_rejects_invalid_condition', 'Submitting an invalid condition string on device return is rejected.', 'Redirect with error message; checkout status remains active.', 'Pass'),
    ('10', 'test_delete_device_shows_confirmation_then_removes', 'GET renders confirmation dialog; POST confirms deletion.', 'GET returns 200 with confirm template; POST redirects and deletes device.', 'Pass'),
    ('11', 'test_unknown_url_renders_custom_404_page', 'Accessing non-existent URL renders custom branded 404 page.', 'HTTP 404 status; 404.html template rendered without technical traceback.', 'Pass'),
    ('12', 'test_server_error_renders_custom_500_page', 'Unhandled server error renders custom branded 500 page.', 'HTTP 500 status; 500.html template rendered without technical traceback.', 'Pass'),
]
for row_data in tests_data:
    row = t5.add_row()
    for c_idx, val in enumerate(row_data):
        set_cell(row.cells[c_idx], val, bold=(c_idx in (0, 4)))

# Table 6: 4. Branches and Pull Requests
t6 = doc.tables[6]
while len(t6.rows) > 1:
    t6._tbl.remove(t6.rows[-1]._tr)

branches_data = [
    ('fix/checkout-race-condition', 'develop', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/31', 'Atomic lock (select_for_update) on pending checkout request fulfilment to prevent double booking.'),
    ('hardening/error-pages', 'develop', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/32', 'Custom 404, 500, and 403 error templates and handlers replacing Django debug pages.'),
    ('hardening/access-control', 'develop', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/33', 'Enforce POST-only logout and CSRF protection across authentication views.'),
    ('test/core-feature-tests', 'develop', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/34', 'Automated core feature hardening test suite (12 tests) and PD1 standard regression tests (11 tests).'),
    ('develop', 'main', 'https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1/pull/35', 'Project Development 3 Core Feature Hardening Increment Release.'),
]
for row_data in branches_data:
    row = t6.add_row()
    for c_idx, val in enumerate(row_data):
        set_cell(row.cells[c_idx], val, bold=(c_idx==0))

# Section 5: Evidence Screenshots Paragraphs
for p in doc.paragraphs:
    if '[Screenshot 1 – caption]' in p.text:
        p.text = 'Figure 2: Server-side validation error on device creation form displaying inline field error message for missing category.'
        set_run_font(p.runs[0], size_pt=9.5, italic=True)
        r = p.insert_paragraph_before().add_run()
        r.add_picture('docs/screenshots/screenshot_1_validation.png', width=Inches(5.8))
    elif '[Screenshot 2 – caption]' in p.text:
        p.text = 'Figure 3: Blocked access attempt (custom 403 Forbidden page) when unauthorized employee attempts to access admin device inventory.'
        set_run_font(p.runs[0], size_pt=9.5, italic=True)
        r = p.insert_paragraph_before().add_run()
        r.add_picture('docs/screenshots/screenshot_2_blocked_access.png', width=Inches(5.8))
    elif '[Screenshot 3 – caption]' in p.text:
        p.text = 'Figure 4: Custom branded 404 Page Not Found error screen with navigation recovery actions replacing technical debug pages.'
        set_run_font(p.runs[0], size_pt=9.5, italic=True)
        r = p.insert_paragraph_before().add_run()
        r.add_picture('docs/screenshots/screenshot_3_custom_404.png', width=Inches(5.8))

# Table 7: 6. Remaining Tasks
t7 = doc.tables[7]
while len(t7.rows) > 1:
    t7._tbl.remove(t7.rows[-1]._tr)

tasks_data = [
    ('1', 'Supabase Cloud Storage Integration', 'Migrate local media/ photo storage to Supabase Cloud Storage bucket for production persistence.', 'High', 'Project Development 4 / Deployment'),
    ('2', 'Email Loan Reminders', 'Automated email alerts for loan approval, upcoming due dates, and overdue equipment notifications.', 'Medium', 'Project Development 4'),
    ('3', 'Audit Trail Archival', 'Scheduled database snapshots and historical checkout archive exports.', 'Low', 'Deployment Increment'),
]
for row_data in tasks_data:
    row = t7.add_row()
    for c_idx, val in enumerate(row_data):
        set_cell(row.cells[c_idx], val, bold=(c_idx==0))

# Table 8: 7. Outstanding Issues
t8 = doc.tables[8]
while len(t8.rows) > 1:
    t8._tbl.remove(t8.rows[-1]._tr)

issues_data = [
    ('ISS-02', 'Uploaded media is stored locally under media/ directory.', 'Upload a profile photo or maintenance damage image; file is saved under local media/ storage.', 'Minor', 'Open – intentional for local development and hardening; cloud bucket migration targeted for deployment.'),
]
for row_data in issues_data:
    row = t8.add_row()
    for c_idx, val in enumerate(row_data):
        set_cell(row.cells[c_idx], val, bold=(c_idx==0))

# Table 9: 8. Test Accounts
t9 = doc.tables[9]
while len(t9.rows) > 1:
    t9._tbl.remove(t9.rows[-1]._tr)

accounts_data = [
    ('IT Admin', 'admin_pd2 (admin_pd2@example.com)', 'AssetTrack123!'),
    ('Employee', 'employee_pd2 (employee_pd2@example.com)', 'AssetTrack123!'),
]
for row_data in accounts_data:
    row = t9.add_row()
    for c_idx, val in enumerate(row_data):
        set_cell(row.cells[c_idx], val, bold=(c_idx==0))

# Section 9: Declaration
for p in doc.paragraphs:
    if 'Name: [Firstname Lastname]' in p.text:
        p.text = 'Name: Bucog, Ken Edrian'
        set_run_font(p.runs[0], bold=True)
    elif 'Date: [MM/DD/YYYY]' in p.text:
        p.text = 'Date: 11/28/2026'
        set_run_font(p.runs[0], bold=True)

output_docx = 'docs/AssetTrack-Bucog-KenEdrian-G1-PD3.docx'
doc.save(output_docx)
print(f'Successfully generated {output_docx}')
