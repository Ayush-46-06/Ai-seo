# AI SEO Platform Agent Guide

## Project map

- `backend/` is a Django REST Framework application split into domain apps: `accounts`, `websites`, `audits`, `payments`, `reports`, `process_status`, and AI-related apps.
- `frontend/` is a React 19 + Vite + Tailwind SPA. Routes and protected admin/client boundaries are defined in `frontend/src/App.jsx`.
- Backend API registration is centralized in `backend/config/urls.py`; frontend HTTP clients live in `frontend/src/services/` and `frontend/src/admin/services/`.
- Audit execution crosses the authenticated start view, Celery orchestration, crawler/parser, persisted `ProcessStatus`, and the audit detail UI. For audit changes, inspect the whole path through `backend/audits/views.py`, `backend/audits/tasks.py`, `backend/audits/crawler.py`, `backend/process_status/`, and `frontend/src/client/audits/`.

## Commands

Backend, from `backend/` with the project virtual environment active:

```text
python manage.py migrate
python manage.py runserver
python manage.py check
python manage.py test
```

Frontend, from `frontend/`:

```text
npm install
npm run dev
npm run build
npm run lint
```

For setup details, environment variables, and service startup see [`README.md`](README.md). The frontend package scripts are defined in [`frontend/package.json`](frontend/package.json).

## Runtime dependencies

- Celery tasks require Redis at `127.0.0.1:6379`; start a worker separately from the Django server. On Windows, use the worker pool supported by the local setup and verify it against the command in [`commands.txt`](commands.txt).
- The configured default database is PostgreSQL, despite `backend/db.sqlite3` being present. Confirm the active database and `.env` values before diagnosing data or migration problems.
- External integrations include Google PageSpeed, Groq, email, and payments. Tests and local debugging should not make assumptions about their availability.
- Do not expose or commit secrets from backend or frontend `.env` files.

## Coding conventions

- Preserve existing app boundaries and API response shapes. Prefer an existing serializer, service, permission, or process-status helper over introducing a parallel abstraction.
- Keep crawler safety controls intact: URL normalization, same-site filtering, robots checks, allowed extensions, redirect limits, request timeouts, crawl depth/page caps, and persisted progress state. Changes to concurrency or external requests need focused timing and failure-path validation.
- Treat `ProcessStatus.metadata` as the source for live progress details. Do not fabricate page totals, current URLs, or ETAs in the UI when discovery is still in progress.
- Admin APIs use the shared permission and standardized response conventions in `backend/config/admin_base.py`.
- Use ASCII for new text unless the surrounding file clearly requires another character set. Avoid unrelated formatting or refactors.

## Validation expectations

- After backend changes, run `python manage.py check` and compile or test the touched app. For crawler work, include a focused test of URL filtering, queue traversal, timeout behavior, or request caps.
- After frontend changes, run `npm run build`; run `npm run lint` when practical, remembering the repository currently has pre-existing lint findings and no frontend test script.
- Existing backend test modules are mostly stubs, so a passing test command does not prove behavioral coverage. Add focused regression tests for meaningful fixes when the task warrants it.
- Never commit changes unless explicitly requested.
