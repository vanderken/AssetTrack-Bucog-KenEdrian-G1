# AssetTrack — Internal IT Asset and Equipment Lending System for Small Businesses

AssetTrack is a Django web application that helps small businesses track company equipment and manage its borrowing and return lifecycle. IT Admins manage inventory, review requests, assign equipment, record returns, and track maintenance. Employees join their company, request equipment, and view their own loans and requests. The system replaces paper logs and spreadsheets with an auditable workflow. It uses a relational database and supports role-based, company-scoped access.

## Live Deployment

- **Live app:** https://assettrack-bucog-kenedrian-g1.onrender.com
- **GitHub repository:** https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1
- **Hosting:** Render (free web service, Gunicorn + WhiteNoise)
- **Database:** Supabase PostgreSQL

Users are split into two roles:

- **IT Admin (staff)** — maintains the equipment inventory and releases, receives
  and tracks borrowed equipment.
- **Employee (borrower)** — joins a company with a code, requests equipment and
  sees only their own loans and requests.

## Intended Features

The table maps the SDD feature IDs to the implemented feature branches. All
nine SDD features and the F-10 platform extension are now implemented in the
application.

| SDD ID | Feature | Status |
| --- | --- | --- |
| F-01 | Accounts, roles and profiles | Working |
| F-02 | Company records and join-code membership | Working |
| F-03 | Equipment and category inventory (Create / Read / Update / Delete) | Working |
| F-04 | Borrowing request and approval queue | Working |
| F-05 | Approval, rejection and direct assignment | Working |
| F-06 | Return recording with condition and due date | Working |
| F-07 | Maintenance logging and resolution workflow | Working |
| F-08 | Usage, overdue and recently-returned reports | Working |
| F-09 | Admin-configurable self-checkout and overdue settings | Working |
| F-10 | Company registration requests and platform administration | Working |

The SDD's section 1.7 describes the earlier PD2 increment; the F-01–F-10 feature
branches listed above supersede that wording. System settings is stored as a
single row with `id = 1`. Its overdue threshold sets the default loan due date,
and overdue reports flag active loans once that due date has passed. Django
admin records are company-scoped, while the dedicated **System Settings** page
is the supported configuration screen. `/admin/` opens the custom AssetTrack
Administration console; it uses the same navigation, cards, tables and dark
theme as the rest of the application rather than the stock Django admin skin.

Accounts, roles and profiles are implemented. Categories are managed under **Categories** with add, edit and protected deletion. Borrowing requests require an available company device or a new-model name, and record the purpose and request timestamp. Approval and direct assignment are transactional and reject any device that already has an active checkout. Returns require an explicit condition on both the active-loan and overdue-report screens, and the database rejects a returned checkout with a blank condition. Maintenance logs require a description, accept an optional photo up to 5 MB, and a device returns to service only after every open log is resolved.

## Core Feature — Equipment Borrowing Lifecycle (Vertical Slice)

The core feature is the **borrowing and returning of equipment**. It works end to
end through every layer of the system:

- **Database:** `Device`, `Category`, `Checkout` and `MaintenanceLog` models with
  migrations in `assets/migrations/`. Records use `ForeignKey` relationships to
  `accounts.User` (creator, borrower, approving staff) and `accounts.Company`.
  A checkout records the requested device or model, expected return date, actual
  return date and the condition of the equipment when returned.
- **Backend:** Django forms, views and URL routes in `assets/` implement inventory
  CRUD, checkout requests, approvals/rejections, direct assignment, returns and
  condition recording. Every view requires login and enforces role and company
  scoping.
- **Frontend:** Templates in `templates/assets/` and `templates/base.html` provide
  the clickable inventory table, add/edit/delete forms, request form, approval
  queue, active-loan table with a return-condition selector, and dashboards.

### Admin flow

1. Log in as an IT Admin and set up (or join) a company.
2. **Devices → Add Device** to stock equipment; use row **Edit** and **Delete**
   to maintain it. A device with checkout history cannot be deleted.
3. **Requests** to approve or reject employee requests. A request for a new model
   opens a prefilled Add Device form that fulfils it.
4. **Assign Device** for a direct staff-issued loan.
5. **Active Checkouts** → choose the return condition → **Mark Returned**. A
   damaged return automatically places the device Under Repair.

### Employee flow

1. Log in as an Employee and join a company using its code.
2. The employee dashboard shows active loans, pending requests and available pool.
3. **Request a Device** submits a request for an available item or for a new model.
4. Requests are linked to the employee (`Checkout.employee` and `created_by`),
   and employees only see their own records.

### Validation and business rules

- Required fields, unique asset tags and serial numbers, and date formats are
  validated by Django ModelForms; errors render inline with clear messages.
- A request must name an available device **or** a requested model name.
- Due dates cannot be in the past.
- Only available devices can be requested or assigned; returning a device makes
  it available again unless it was returned damaged.
- Devices with checkout history cannot be deleted.
- Cross-company record IDs are rejected, and employees cannot access admin pages.

## Standard Features (Project Development 1)

- Account registration (`/accounts/register/`)
- Login / logout (`/accounts/login/`, `/accounts/logout/`)
- Role-based dashboards (`/accounts/dashboard/admin/`,
  `/accounts/dashboard/employee/`)
- User profile view and edit (`/accounts/profile/`, `/accounts/profile/edit/`)

## Tech Stack

- Python 3.12+, Django 5.1.5
- SQLite by default; PostgreSQL via Supabase (`psycopg[binary]`) when configured
- `python-dotenv`, `Pillow`, Bootstrap 5 + Bootstrap Icons (CDN)

## Setup

1. Clone the repository and enter it:

   ```bash
   git clone https://github.com/vanderken/AssetTrack-Bucog-KenEdrian-G1.git
   cd AssetTrack-Bucog-KenEdrian-G1
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Choose a database option.

   **Option 1 — Local SQLite (no setup, recommended for a quick checkout).**
   Do **not** create a `.env` file. With no `.env` and no `DB_*` environment
   variables, `assettrack/settings.py` detects that no external database is
   configured and points Django at a local `db.sqlite3` file. It also enables
   `DEBUG` and uses a development-only secret key so the project runs without
   credentials. Run:

   ```bash
   python manage.py migrate
   ```

   `migrate` creates `db.sqlite3` on first run, and all data stays in that file
   on your machine. Nothing is sent to Supabase. Continue to step 5 to start
   the server.

   **Option 2 — Supabase / external PostgreSQL.** Create a Supabase project,
   then in **Project Settings → Database → Connection string (Session pooler)**
   copy the connection details. Create a `.env` file in the project root
   (beside `manage.py`) with:

   ```env
   DJANGO_SECRET_KEY=replace-with-a-long-random-string
   DJANGO_DEBUG=False
   DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
   DB_NAME=postgres
   DB_USER=postgres.your-project-ref
   DB_PASSWORD=your-supabase-password
   DB_HOST=aws-1-xxx.pooler.supabase.com
   DB_PORT=6543
   DB_SSLMODE=require
   ```

   Generate a secret key with
   `python -c "import secrets; print(secrets.token_urlsafe(50))"`.
   The `.env` file is gitignored and must never be committed. Leave
   `DB_SSLMODE` unset for a local Postgres server; set it to `require` for
   hosted databases such as Supabase. To use a different Django database
   backend, set `DB_ENGINE` (for example `django.db.backends.mysql`) and
   install that backend's driver yourself; failure to do so is the only case
   where `pip install -r requirements.txt` alone is not enough.

5. Apply migrations and start the server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

   `migrate` creates `db.sqlite3` automatically in the zero-config setup and
   seeds the two Test Accounts listed below. Open http://127.0.0.1:8000/ — you
   will be redirected to the login page.

6. Log in with one of the seeded Test Accounts below, or register your own
   **IT Admin** and **Employee** accounts through the UI. Log in as the admin to
   set up the company; employees join using the company code shown on the admin
   Company page.

7. Run the automated test suite (uses a fast isolated SQLite test database; production/Supabase data is completely unaffected):

   ```bash
   # Run all 152 automated tests
   python manage.py test

   # Run core feature hardening tests only
   python manage.py test assets.tests.CoreFeatureHardeningTests

   # Run custom 404/500/403 error page tests
   python manage.py test assets.tests.ErrorPageTests

   # Run standard feature regression tests (accounts)
   python manage.py test accounts.tests.StandardFeatureRegressionTests
   ```

## Deployment

Set these environment variables on the host. Do not commit `.env`.

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-string
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-domain.example
DJANGO_SECURE_SSL_REDIRECT=True
DJANGO_SECURE_HSTS_SECONDS=31536000
DB_NAME=postgres
DB_USER=postgres.your-project-ref
DB_PASSWORD=your-supabase-password
DB_HOST=aws-1-xxx.pooler.supabase.com
DB_PORT=6543
DB_SSLMODE=require
DB_CONN_MAX_AGE=0
SEED_DEMO_DATA=True
```

`DB_SSLMODE` is optional and only applies to PostgreSQL; omit it for a local
Postgres server, or set it to `require` for Supabase. `DB_CONN_MAX_AGE=0` is the
safe default for Supabase's transaction pooler (port `6543`); use `600` only with
the session pooler (port `5432`). `SEED_DEMO_DATA=True` makes the build create the
company, one account per role and the sample borrowing data (the command is
idempotent). Generate a real secret key with
`python -c "import secrets; print(secrets.token_urlsafe(50))"`.
Replace `DJANGO_ALLOWED_HOSTS` with the actual deployed hostname. On Render,
`RENDER_EXTERNAL_HOSTNAME` is added automatically, so the variable can be left
unset.

### Maintenance photo storage

Maintenance and profile photos use Supabase Storage when the following values
are set on the hosting service. The bucket `maintenance-photos` should remain
private. In Supabase Storage settings, enable the S3 connection and generate an
S3 access key pair. Copy the endpoint and region shown there, then add these
variables to Render:

| Variable | Value |
| --- | --- |
| `SUPABASE_STORAGE_BUCKET` | `maintenance-photos` |
| `SUPABASE_S3_ENDPOINT` | The S3 endpoint from Supabase Storage settings, usually `https://<project-ref>.storage.supabase.co/storage/v1/s3` |
| `SUPABASE_S3_REGION` | The S3 region shown in Supabase Storage settings |
| `SUPABASE_S3_ACCESS_KEY` | The generated S3 access key ID |
| `SUPABASE_S3_SECRET_KEY` | The generated S3 secret access key |

Keep both S3 keys only in Render environment variables. The S3 keys have broad
Storage access and must never be committed or placed in browser code. Django
creates temporary signed links for photos in this private bucket. Without all
four S3 connection values, local development stores uploads in the local media
folder.

To seed an already-deployed database without a rebuild, open the Render Shell
and run:

```bash
python manage.py seed_demo_data
```

On Render, use these commands:

```bash
Build: pip install -r requirements.txt && bash deploy.sh build
Start: bash deploy.sh start
```

The script runs Django checks, migrations and `collectstatic` during build, then
Gunicorn on `$PORT` (Render supplies it; default `8000`). Static files are
served by WhiteNoise.

## Test Accounts

| Role | Username | Password | Company |
| --- | --- | --- | --- |
| IT Admin | `admin_pd2` | `AssetTrack123!` | KMB |
| Employee | `employee_pd2` | `AssetTrack123!` | KMB |

With **Option 1** (no `.env`), `python manage.py migrate` creates these accounts
and the `KMB` company automatically in `db.sqlite3`, so you can log in at
`/accounts/login/` immediately. The data migration is skipped for
Supabase/live databases and for the automated test suite.

For a hosted database, run the seeding command once:

```bash
python manage.py seed_demo_data
```

It creates or refreshes the same two accounts, the `KMB` company, five sample
devices (laptop, projector, camera, microphone, tablet), an active loan, a
pending request, a returned loan and an open maintenance log so every part of the
borrowing lifecycle can be demonstrated. Set `SEED_DEMO_DATA=True` on Render to
run it automatically during the build.

## Documentation

- `docs/AssetTrack-Bucog-KenEdrian-G1-PD3.pdf` — Project Development 3 Hardening Report (PDF).
- `docs/AssetTrack-Bucog-KenEdrian-G1-PD3.docx` — Project Development 3 Hardening Report (editable source).
- `docs/AssetTrack-Bucog-KenEdrian-G1-PD2.pdf` — Project Development 2
  Implementation / Completion Report.
- `docs/AssetTrack-Bucog-KenEdrian-G1-PD2-filled.docx` — editable report source.
