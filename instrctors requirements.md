# AssetTrack – Instructor Requirements (CSIT327-G1, Information Management 2)

Student: Bucog, Ken Edrian | Section: G1
System name: AssetTrack
Repository name format: SystemName-Lastname-Firstname-Section → `AssetTrack-Bucog-KenEdrian-G1`
Repository: https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1 (must be **Public**)

Use this file as the single source of truth. When reviewing or changing the project, follow it strictly. If something in the project does not match this file, report the mismatch. Do not assume it is correct.

---

## Branching Strategy (required for PD2 and PD3)

- `main`: stable code only. No direct commits.
- `develop`: the integration branch, created from `main`.
- Work branches, created from `develop`:
  - `feature/<feature-name>` for new features in PD2 (e.g., `feature/appointment-booking`)
  - `fix/<issue>` for bug fixes (e.g., `fix/iss-01-profile-photo`)
  - `hardening/<area>` for hardening work (e.g., `hardening/access-control`)
  - `test/<area>` for tests (e.g., `test/core-feature-tests`)
- Workflow: work branch → Pull Request into `develop` → Pull Request from `develop` into `main`.
- Do not delete merged branches.
- Minimum PD2: 2 feature branches, 2 merged PRs into `develop`, 1 merged PR from `develop` into `main`.
- Minimum PD3: 3 work branches, 3 merged PRs into `develop`, 1 merged PR from `develop` into `main`.
- Commits after the deadline are not counted.

---

## 0. Review Instructions for the AI (strict mode)

- Act as a strict instructor. Check every requirement in this file, in this order:
  1. Project Development 1 (PD1) and its requirements
  2. Project Development 2 (PD2) report and its requirements
  3. Project Development 3 (PD3) report and its requirements
  4. The approved proposal
  5. The SDD, especially the ERD and the business rules
- For each item, state: **Met**, **Partly met**, or **Not met**, and give the evidence (file path, commit, PR, test name, or screenshot number).
- Do not mark an item "Done" or "Fixed" unless the code, the commit, or the PR proves it.
- Check commit dates against deadlines. Only work committed and pushed on or before a deadline counts.
- Check that every PR link in a report points to a real, merged PR.
- Check that every test name in a report exists in the code, and that the test count matches the real `python manage.py test` result.
- Check that no secret (`.env`, passwords, Supabase keys) is committed.
- Keep explanations simple and short. Use plain English. Give exact steps the student can follow.
- Do not invent PR numbers, commit hashes, test results, or screenshots.

---

## 1. Project Development 1 – Account Feature

**Due:** November 17, 2026, 12:00 PM. Multiple submissions allowed.

Begin building the approved IM2 project. In this first phase, set up the project and build the **Account Feature**, which the rest of the system depends on.

### Technology stack (required)
- Full stack Django (Django handles backend and frontend through Django templates).
- Database: PostgreSQL or Supabase (Supabase uses PostgreSQL).
- **Do not use SQLite for the final setup.**

### Required feature: Account Feature

**1. Account registration**
- Users create an account through a registration form.
- Validate input: required fields, valid email format, unique username/email, password confirmation must match.
- Passwords must be hashed. Use Django's built-in authentication. Never store plain-text passwords.
- Show clear success and error messages.

**2. Login / logout**
- Registered users log in with their credentials.
- Show an error message when credentials are invalid.
- Users can log out, which ends their session.
- Protect pages that need a logged-in user (for example, with `@login_required`). A logged-out user who opens them is sent to the login page.

**3. Role-based user dashboard**
- At least two user roles that fit the project (for example Admin and Customer, or Staff and Member).
- After login, each user goes to the dashboard for their role.
- Each dashboard shows content and navigation that fit that role.
- A user must not open another role's dashboard by typing its URL.

**4. User profile**
- Logged-in users view their profile information.
- Users update profile details (for example name, email, contact number, or profile photo).
- Users can only view and edit their own profile.

### GitHub requirements (PD1)
- Repository name: `SystemName-Lastname-Firstname-Section`.
- Repository is **Public**.
- Commit and push regularly. Commit history must show progress over time, not one upload at the end.
- Do not push secrets. Keep database credentials and Supabase keys in `.env`. Add `.env` to `.gitignore`.
- Also exclude `venv/` and `__pycache__/` in `.gitignore`.
- Include a `requirements.txt`.

---

## 2. Project Development 2 – Core Feature (Vertical Slice)

**Due:** November 18, 2026, 6:00 PM. Multiple submissions allowed.

Continue building the IM2 project in the **same GitHub repository** used for PD1. Build **one core feature** of the system as a full working vertical slice. The Standard Features from PD1 must still be complete and working.

### What is a core feature?
The main thing the system exists to do, as described in the approved proposal and SDD. It is **not** login, registration, or profile management.

Examples: online grocery → product ordering/checkout; clinic → appointment booking; library → book borrowing and returning; inventory → stock in / stock out.

### What is a vertical slice?
The feature works end to end through every layer:
- **Database:** models and migrations, stored in PostgreSQL/Supabase.
- **Backend:** Django views, forms, and URL routes that handle the logic.
- **Frontend:** Django templates the user actually clicks through.

A feature that only exists in the Django admin, only in the database, or only as a UI with no saved data does **not** count.

### Requirements for the core feature
1. **Fully working:** a user completes the whole feature flow through the UI.
2. **Data persistence:** all records saved to and read from PostgreSQL/Supabase.
3. **CRUD:** Create, Read, Update, Delete for the feature where they apply.
4. **Input validation:** required fields, correct formats, business rules. Show clear error and success messages.
5. **Integration with Account Feature:** only logged-in users access the feature. Records link to the user who created them (ForeignKey to User). Users only view and change their own records unless their role allows otherwise.
6. **Role-based access:** the feature behaves by role and appears on the correct role dashboards.
7. **Relationships:** models use proper ForeignKey / ManyToMany that follow the ERD.

### Standard features (from PD1) – must still work
- Account Registration
- Login / Logout
- Role-Based User Dashboard
- User Profile

### Implementation / completion report (PD2)
- Fill out the official template: **PD-Completion-Report-Template.docx**. Do not remove any section.
- It covers: features implemented, branches and pull requests, remaining tasks, outstanding issues, test accounts.
- Save as PDF named: `SystemName-Lastname-Firstname-Section-PD2.pdf`
- Submit it and commit it to a `docs/` folder in the repository.

### GitHub requirements (PD2)
- Same repository, set to Public.
- Keep `.env` in `.gitignore` and keep `requirements.txt` updated.
- Update `README.md` with the core feature description and setup steps.
- Commit regularly with clear messages (for example "Add booking form validation", not "update" or "final").

**Branching strategy:**
- `main`: stable code only. **No direct commits.**
- `develop`: integration branch, created from `main`.
- `feature/<feature-name>`: one branch per feature, created from `develop` (for example `feature/appointment-booking`).
- Workflow: feature branch → Pull Request into `develop` → when the increment is done, Pull Request from `develop` into `main`.
- Do not delete merged feature branches.
- **Minimum:** 2 feature branches, 2 merged PRs into `develop`, and 1 merged PR from `develop` into `main`.

**Submission rule:** the project is evaluated by **commit dates**. Only work committed and pushed on or before the deadline is checked, including the PD2 report and the merge from `develop` into `main`. Commits after the deadline are not considered, even if the form was submitted on time.

---

## 3. Project Development 3 – Hardening of Core Features

**Due:** December 1, 2026, 11:59 PM. Multiple submissions allowed.

In this increment, **do NOT add new features**. Make the existing core feature (from PD2) and the Standard Features reliable, secure, and tested. Continue in the same GitHub repository.

**Hardening** means making a working feature hard to break. The system must handle wrong input, unauthorized users, and unexpected actions without crashing, leaking data, or saving bad records.

### Requirement 1 – Fix PD2 outstanding issues
- Resolve every issue listed in the PD2 report. If one cannot be fixed, explain why in the PD3 report.

### Requirement 2 – Validation and error handling
- Server-side validation on every core feature form. HTML `required` alone is not enough.
- Enforce business rules (for example no double booking, no negative stock, no past dates where not allowed).
- Clear success and error messages for every action.
- Custom **404** and **500** error pages. No Django debug or traceback pages.
- Invalid URLs or IDs must not crash the system (use `get_object_or_404`).

### Requirement 3 – Security and access control
- Every core feature view requires login.
- Check roles **in the view itself**, not only by hiding buttons in the template.
- A user must not view or edit another user's record by changing the ID in the URL.
- CSRF token on **every** POST form.
- Delete and update actions use POST only, never GET.
- Use the Django ORM. No raw SQL built from user input, and no `|safe` on user input.
- Secrets stay in `.env`. `DEBUG` must be controlled from `.env`.

### Requirement 4 – Data integrity and database
- Proper model constraints: unique, null/blank, choices, validators.
- Correct `on_delete` behavior for every ForeignKey (CASCADE / PROTECT / SET_NULL).
- Wrap multi-step saves in `transaction.atomic()`.
- Prevent duplicate submissions (redirect after POST).
- Use `select_related` / `prefetch_related` on list pages where needed.
- Delete actions must ask for confirmation.

### Requirement 5 – Automated tests
- At least **8 Django test cases** for the core feature (in `tests.py` or a `tests/` folder).
- Include at least one test each for: **valid input, invalid input, login required, and blocked access to another user's record.**
- All tests must pass with: `python manage.py test`

### Standard features (from PD1) – must still work
- Account Registration, Login / Logout, Role-Based User Dashboard, User Profile.

### PD3 hardening report
- Fill out the official template: **PD3-Hardening-Report-Template.docx**. Do not remove any section.
- It covers: PD2 issues resolved, hardening checklist with evidence, test results, branches and pull requests, remaining tasks, outstanding issues, test accounts.
- Save as PDF named: `SystemName-Lastname-Firstname-Section-PD3.pdf`
- Commit it to the `docs/` folder in the repository.

### GitHub requirements (PD3)
- Same repository: `SystemName-Lastname-Firstname-Section`, set to Public.
- Keep `.env` in `.gitignore` and keep `requirements.txt` updated.
- Update `README.md` with how to run the tests.
- Commit regularly, with clear commit messages.

- **Minimum:** 3 work branches, 3 merged PRs into `develop`, and 1 merged PR from `develop` into `main`.

**Submission rule:** same as PD2. Only work committed and pushed on or before the deadline is checked, including the PD3 report and the merge from `develop` into `main`.

---

## 4. Approved Proposal

**Title:** AssetTrack: An Internal IT Asset and Equipment Lending System for Small Businesses
**Stack:** Python (Django) + Supabase
**Status:** Approved (Attempt 2, Nov 16, 2026)

### Overview
AssetTrack is a simple web-based system that manages company IT equipment such as laptops, monitors, chargers, and peripherals. It tracks which employee holds each device, the condition of the hardware, and the borrowing history. IT staff register devices, assign equipment to staff, process returns, and flag damaged units.

The system replaces manual spreadsheets with a relational database. When a device is assigned or returned, its availability status updates automatically to prevent double-booking or lost company property.

### Users
- **IT Support Staff / Admin:** adds hardware to inventory, assigns devices to employees, marks returned items.
- **Employees:** views assigned items, browses available gear, submits borrow/request forms.

### Problem and objectives
Small companies track laptops and equipment with shared spreadsheets or paper logs. This causes misplaced gear, unreturned items when staff leave, and no record of who broke or lost a device.

Objectives:
1. Manage records (create, read, update, delete) for devices, categories, employees, departments, checkouts, and maintenance logs.
2. Search and filter equipment by serial number, device type, and availability status (Available, Borrowed, Under Repair).
3. Enforce database rules so checked-out items cannot be re-assigned until officially returned.
4. Establish basic user roles separating regular employees from IT administrators.
5. Generate a summary report showing currently active checkouts, overdue returns, and damaged equipment counts.

### Scope
**In scope:**
- Device inventory catalog (Asset Tag, Serial Number, Model, Category, Status).
- Employee and department directory.
- Checkout and return transaction logging with return dates.
- Damage and maintenance log per device.
- Summary report of overdue items and equipment distribution.
- Admin vs. Employee login permissions.

**Out of scope:**
- No automated barcode scanner drivers (manual asset tag entry or standard USB keyboard barcode readers only).
- No email or SMS notifications.
- Single office location only.
- No purchasing, billing, or depreciation calculations.

---

## 5. SDD – Software Design Document (review rules)

The SDD is very important, especially the **ERD** and the **business rules**. Check that:
- Every feature in Section 2.0 lists the tables it uses, and those tables exist in the code.
- Every business rule in Section 3.0 is numbered, testable, and has an enforcement method that exists in the code (database constraint, form validation, view logic, or decorator).
- The ERD shows every entity, primary key, foreign key, and cardinality, in crow's foot notation.
- Every entity in the ERD has a data dictionary table.
- The data dictionary matches the real database columns, including NULL / NOT NULL, defaults, and unique constraints.
- The revision history is updated for every change.
- The table of contents is updated.
- Section 1.0 describes the system, including problem, solution, objectives, scope, and limitations.
- The checklist at the end of the SDD is true. Do not mark an item ✓ unless it is true.

---

## 6. Standard Quality Rules (apply to all increments)

- Clear commit messages. Never "update", "final", "safe rail", "before hardening", or "addition".
- Public repository. No secrets committed. `.env`, `venv/` / `.venv/`, and `__pycache__/` ignored.
- `requirements.txt` up to date.
- `README.md` explains the project, the core feature, setup steps, and how to run tests.
- Reports (PD2, PD3) match the code, the commit history, and the PR links exactly.
- No claim in a report that the code does not support.
- Test accounts in reports must work. Use test passwords only.