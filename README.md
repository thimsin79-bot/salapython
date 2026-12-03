# Django-template

A small Django student-list demo (list, detail, create, edit, delete) with search, pagination and a responsive light theme.

## Local development

```powershell
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Set `DJANGO_DEBUG=true` locally when editing templates.

## Push to Git & auto-deploy to Vercel

This project is configured for Vercel's native Django runtime:
- `vercel.json` pins `"framework": "django"`.
- `.python-version` pins Python `3.12` (compatible with `Django>=5.0`).
- `student/wsgi.py` exposes `application` (and `app`).
- `student/settings.py` configures `STATIC_ROOT`, `.vercel.app` / `VERCEL_*` hosts, `CSRF_TRUSTED_ORIGINS`, and `SECURE_PROXY_SSL_HEADER`.

### 1. Push changes to GitHub

```powershell
git add .
git commit -m "Prepare Django project for Vercel auto-deploy"
git push origin main
```

### 2. Connect repository to Vercel (for auto-deploy on every push)

Option A — **Vercel Dashboard**:
1. Go to [Vercel](https://vercel.com/new) and import `sengchhunyeang/Django-template`.
2. Confirm the Framework Preset is **Django**.
3. Add environment variables in **Project Settings → Environment Variables**:
   - `DJANGO_SECRET_KEY`: strong random secret string
   - `DJANGO_DEBUG`: `False`
   - `DATABASE_URL` (optional while using the in-memory `STUDENTS` list; required once models/admin use a database, e.g. Neon Postgres)
4. Click **Deploy**. Every push to `main` will auto-deploy to Production, and pull requests will generate Preview deployments.

Option B — **Vercel CLI**:

```powershell
vercel link --yes
vercel git connect
vercel --prod
```

## Dev log

See [DEVLOG.md](DEVLOG.md) for what was done today and what to do next.
