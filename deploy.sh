#!/usr/bin/env bash
set -euo pipefail

required_vars=(DJANGO_SECRET_KEY DB_NAME DB_USER DB_PASSWORD DB_HOST)
for name in "${required_vars[@]}"; do
  if [[ -z "${!name:-}" ]]; then
    echo "Missing required environment variable: $name" >&2
    exit 1
  fi
done

if [[ "${DJANGO_DEBUG:-}" != "False" ]]; then
  echo "DJANGO_DEBUG must be set to False for deployment." >&2
  exit 1
fi

if [[ "${DJANGO_SECRET_KEY}" == "replace-with-a-long-random-string" ]]; then
  echo "Set DJANGO_SECRET_KEY to a real random value." >&2
  exit 1
fi

if (( ${#DJANGO_SECRET_KEY} < 50 )) || [[ "${DJANGO_SECRET_KEY}" == django-insecure-* ]]; then
  echo "DJANGO_SECRET_KEY must be at least 50 random characters and not Django-generated." >&2
  exit 1
fi

if [[ -z "${DJANGO_ALLOWED_HOSTS:-}" && -z "${RENDER_EXTERNAL_HOSTNAME:-}" ]]; then
  echo "Set DJANGO_ALLOWED_HOSTS or let Render provide RENDER_EXTERNAL_HOSTNAME." >&2
  exit 1
fi

if [[ -n "${DJANGO_ALLOWED_HOSTS:-}" ]]; then
  case "${DJANGO_ALLOWED_HOSTS}" in
    your-domain.example|127.0.0.1,localhost)
      echo "Set DJANGO_ALLOWED_HOSTS to the deployed hostname." >&2
      exit 1
      ;;
  esac
fi

build() {
  python manage.py check
  python manage.py migrate --noinput
  python manage.py collectstatic --noinput
}

start() {
  if command -v gunicorn >/dev/null 2>&1; then
    exec gunicorn assettrack.wsgi:application --bind "0.0.0.0:${PORT:-8000}"
  fi
  exec python manage.py runserver "0.0.0.0:${PORT:-8000}"
}

case "${1:-all}" in
  build) build ;;
  start) start ;;
  all) build; start ;;
  *)
    echo "Usage: $0 {build|start|all}" >&2
    exit 1
    ;;
esac
