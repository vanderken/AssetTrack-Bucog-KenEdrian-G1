import os
import sys
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# A fresh checkout has no .env file, so default to a self-contained local
# setup: SQLite, DEBUG on and a development-only secret key. Supplying an
# external database (or an explicit DB_ENGINE) switches to deployment mode.
DB_ENV_VARS = ("DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST")
provided_db_vars = [
    name for name in DB_ENV_VARS if os.environ.get(name, "").strip()
]
requested_engine = os.environ.get("DB_ENGINE", "").strip()
LOCAL_SETUP = not provided_db_vars and not requested_engine

DEBUG = os.environ.get(
    "DJANGO_DEBUG", "True" if LOCAL_SETUP else "False"
) == "True"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "").strip()
if not SECRET_KEY:
    if LOCAL_SETUP:
        SECRET_KEY = "django-insecure-local-development-only-set-DJANGO_SECRET_KEY"
    else:
        raise RuntimeError(
            "DJANGO_SECRET_KEY must be set when an external database is configured."
        )
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
]
render_host = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if render_host and render_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(render_host)

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = os.environ.get(
        "DJANGO_SECURE_SSL_REDIRECT", "False" if LOCAL_SETUP else "True"
    ) == "True"
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "assets",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "assettrack.middleware.AdminAccessMiddleware",
    "accounts.middleware.DisabledCompanyMiddleware",
    "assettrack.middleware.Custom404Middleware",
    "assettrack.middleware.Custom500Middleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

if "test" not in sys.argv:
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "assettrack.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "accounts.context_processors.admin_notification_counts",
            ],
        },
    },
]

WSGI_APPLICATION = "assettrack.wsgi.application"

# Tests always use a fast, isolated in-memory SQLite database.
if "test" in sys.argv:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }
elif LOCAL_SETUP:
    # Zero configuration: `python manage.py migrate` just works on a clone.
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    if not requested_engine and len(provided_db_vars) != len(DB_ENV_VARS):
        missing = [name for name in DB_ENV_VARS if name not in provided_db_vars]
        raise RuntimeError(
            "Incomplete database configuration. Set all of "
            + ", ".join(DB_ENV_VARS)
            + " (missing: "
            + ", ".join(missing)
            + "), or remove them to use SQLite."
        )

    engine = requested_engine or "django.db.backends.postgresql"
    db_name = os.environ.get("DB_NAME", "").strip()
    if not db_name and engine == "django.db.backends.sqlite3":
        db_name = str(BASE_DIR / "db.sqlite3")

    default_db = {
        "ENGINE": engine,
        "NAME": db_name,
        "USER": os.environ.get("DB_USER", "").strip(),
        "PASSWORD": os.environ.get("DB_PASSWORD", "").strip(),
        "HOST": os.environ.get("DB_HOST", "").strip(),
        "PORT": os.environ.get("DB_PORT", "").strip(),
    }
    if engine == "django.db.backends.postgresql":
        # Supabase needs TLS; local Postgres servers may not support it.
        # Leave DB_SSLMODE unset to let libpq negotiate automatically.
        sslmode = os.environ.get("DB_SSLMODE", "").strip()
        if sslmode:
            default_db["OPTIONS"] = {"sslmode": sslmode}
        # Hosted poolers (Supabase/Supavisor transaction mode, port 6543) do
        # not support prepared statements or long-lived connections. Keep
        # connections short-lived by default; set DB_CONN_MAX_AGE=600 when
        # connecting through a session pooler (port 5432).
        default_db["CONN_MAX_AGE"] = int(
            os.environ.get("DB_CONN_MAX_AGE", "0") or "0"
        )
        default_db["DISABLE_SERVER_SIDE_CURSORS"] = True
    DATABASES = {"default": default_db}

# Django 5.1's BaseContext.__copy__ calls super().__copy__(), which fails on
# Python 3.14 because the base object has no __dict__. The test client and admin
# template tags copy rendered contexts, so preserve all context metadata as well
# as the dictionary stack.
from django.template import context as _dj_context


def _safe_base_context_copy(self):
    duplicate = object.__new__(self.__class__)
    duplicate.__dict__.update(self.__dict__)
    duplicate.dicts = self.dicts[:]
    return duplicate


_dj_context.BaseContext.__copy__ = _safe_base_context_copy

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Manila"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_STORAGE = "whitenoise.storage.CompressedStaticFilesStorage"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

supabase_storage_values = {
    "SUPABASE_S3_ENDPOINT": os.environ.get("SUPABASE_S3_ENDPOINT", "").strip(),
    "SUPABASE_S3_REGION": os.environ.get("SUPABASE_S3_REGION", "").strip(),
    "SUPABASE_S3_ACCESS_KEY_ID": (
        os.environ.get("SUPABASE_S3_ACCESS_KEY_ID", "").strip()
        or os.environ.get("SUPABASE_S3_ACCESS_KEY", "").strip()
    ),
    "SUPABASE_S3_SECRET_ACCESS_KEY": (
        os.environ.get("SUPABASE_S3_SECRET_ACCESS_KEY", "").strip()
        or os.environ.get("SUPABASE_S3_SECRET_KEY", "").strip()
    ),
}
supabase_storage_configured = any(supabase_storage_values.values())

if supabase_storage_configured:
    missing_storage_values = [
        name for name, value in supabase_storage_values.items() if not value
    ]
    if missing_storage_values and os.environ.get("RENDER", "").lower() == "true":
        missing_names = [
            "SUPABASE_S3_ACCESS_KEY_ID or SUPABASE_S3_ACCESS_KEY"
            if name == "SUPABASE_S3_ACCESS_KEY_ID"
            else "SUPABASE_S3_SECRET_ACCESS_KEY or SUPABASE_S3_SECRET_KEY"
            if name == "SUPABASE_S3_SECRET_ACCESS_KEY"
            else name
            for name in missing_storage_values
        ]
        raise RuntimeError(
            "Incomplete Supabase Storage configuration. Missing: "
            + ", ".join(missing_names)
        )

if supabase_storage_configured and not missing_storage_values:
    STORAGES = {
        "default": {
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": {
                "access_key": supabase_storage_values["SUPABASE_S3_ACCESS_KEY_ID"],
                "secret_key": supabase_storage_values["SUPABASE_S3_SECRET_ACCESS_KEY"],
                "bucket_name": os.environ.get(
                    "SUPABASE_STORAGE_BUCKET", "maintenance-photos"
                ).strip(),
                "endpoint_url": supabase_storage_values["SUPABASE_S3_ENDPOINT"],
                "region_name": supabase_storage_values["SUPABASE_S3_REGION"],
                "addressing_style": "path",
                "signature_version": "s3v4",
                "querystring_auth": True,
                "querystring_expire": 3600,
                "file_overwrite": False,
                "default_acl": None,
            },
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
        },
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "accounts:dashboard_redirect"
LOGOUT_REDIRECT_URL = "accounts:login"

SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "http://127.0.0.1",
    "http://localhost",
]
for host in ALLOWED_HOSTS:
    if "*" in host:
        continue
    scheme = "http" if host in ("127.0.0.1", "localhost") else "https"
    origin = f"{scheme}://{host}"
    if origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(origin)
CSRF_FAILURE_VIEW = "accounts.views.csrf_failure_view"
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
