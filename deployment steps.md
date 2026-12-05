# Render deployment steps — AssetTrack

Use this as the fill-in guide for **Configure and deploy your new Web Service** on Render.
Do not commit real secrets to GitHub.

## 1. Source Code

Keep the selected repository:

```text
vanderken / AssetTrack-Bucog-KenEdrian-G1
```

## 2. Configure

| Field | What to enter |
| --- | --- |
| **Name** | `assettrack-bucog-kenedrian-g1` (or keep the default name if available) |
| **Language** | `Python 3` |
| **Branch** | See the branch note below |
| **Region** | `Singapore (Southeast Asia)` |
| **Root Directory** | Leave blank |
| **Build Command** | `pip install -r requirements.txt && bash deploy.sh build` |
| **Start Command** | `bash deploy.sh start` |
| **Compute** | `Free ($0 / month)` is fine for testing; use a paid plan if you need the app to stay awake |

### Branch note

All three branches below point to the same deployment-ready commit:

- `main` — merged and pushed; select this if deploying from the default branch.
- `deployment/render-ready` — dedicated deployment branch.
- `develop` — synced after the merge.

Any of them can be selected in Render. `main` is the recommended default.

### Replace the autofilled start command

Render may autofill something like `gunicorn your_application.wsgi`.
Replace it with:

```bash
bash deploy.sh start
```

`deploy.sh` already runs Gunicorn on the `PORT` that Render provides.

## 3. Environment Variables

Add these in the **Environment Variables** section. Use **Add Environment Variable** one by one, or use **Add from .env** if you are pasting values from your local `.env` file. Never commit `.env` to GitHub.

| Key | Value to enter |
| --- | --- |
| `DJANGO_SECRET_KEY` | A real random key, at least 50 characters. Generate it with the command below. Do not use a key starting with `django-insecure-`. |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_ALLOWED_HOSTS` | Leave this unset on Render, or enter the exact hostname without `https://`, for example `assettrack-bucog-kenedrian-g1.onrender.com`. Render provides `RENDER_EXTERNAL_HOSTNAME` automatically, so this is optional. |
| `DJANGO_SECURE_SSL_REDIRECT` | `True` |
| `DJANGO_SECURE_HSTS_SECONDS` | `31536000` |
| `DB_NAME` | `postgres` |
| `DB_USER` | Your Supabase pooler user, usually `postgres.<project-ref>` |
| `DB_PASSWORD` | Your Supabase database password |
| `DB_HOST` | Your Supabase transaction pooler host, for example `aws-1-xx-xx.pooler.supabase.com` |
| `DB_PORT` | `6543` (transaction pooler) or `5432` (session pooler) |
| `DB_SSLMODE` | `require` |
| `DB_CONN_MAX_AGE` | `0` for port `6543`; `600` for port `5432` |
| `SEED_DEMO_DATA` | `True` to create the demo company, test accounts and sample data during the build |
| `SUPABASE_STORAGE_BUCKET` | `maintenance-photos` |
| `SUPABASE_S3_ENDPOINT` | The S3 endpoint shown in Supabase Storage settings |
| `SUPABASE_S3_REGION` | The S3 region shown in Supabase Storage settings |
| `SUPABASE_S3_ACCESS_KEY` | The generated Supabase S3 access key ID |
| `SUPABASE_S3_SECRET_KEY` | The generated Supabase S3 secret access key |

Generate the secret key locally:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copy the printed value into `DJANGO_SECRET_KEY`. Do not reuse the placeholder `replace-with-a-long-random-string`.

## 4. Deploy

1. Confirm the selected branch is `main`.
2. Confirm the build and start commands match the values above.
3. Confirm all environment variables are filled in.
4. Click **Deploy web service**.

During the build, `deploy.sh` will run Django checks, migrations,
`collectstatic` and, when `SEED_DEMO_DATA=True`, the demo data seeder. Static
files are served by WhiteNoise. With the Supabase S3 variables configured,
uploaded photos are saved in the private `maintenance-photos` bucket and served
through temporary signed links.

## 5. Quick check after deployment

Open:

```text
https://<your-render-host>.onrender.com/accounts/login/
```

Then try an invalid URL such as:

```text
https://<your-render-host>.onrender.com/this-page-does-not-exist/
```

You should see the custom AssetTrack 404 page, not a Django debug page.

Then log in with the test accounts from the README (`admin_pd2` and
`employee_pd2`, password `AssetTrack123!`) and confirm the sample devices and
borrowing records are visible. If they are missing, run
`python manage.py seed_demo_data` in the Render Shell.
