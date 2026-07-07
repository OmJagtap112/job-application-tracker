# Job Application Tracker

A full-stack tool to track job applications, get nudged when a
follow-up is overdue, and see funnel analytics (response rate,
interview rate, time-to-first-response, best sources) — built because
it's genuinely useful during a job search, not just a portfolio piece.

## Stack

- **Backend:** Flask + PostgreSQL + Flask-JWT-Extended
- **Frontend:** React (Vite) + React Router, no CSS framework — plain
  CSS kept intentionally simple so there's no build-tooling overhead
- **Deployment:** Docker Compose (backend, frontend, Postgres)

## Why this is more than CRUD

The interesting part isn't "add/edit/delete an application" — it's:

1. **Status history, not just current status.** Every status change is
   logged with a timestamp (`StatusHistory` table), which is what makes
   it possible to compute things like "average days from applying to
   first response" instead of only ever knowing the *current* state.
2. **Overdue detection.** Different stages get different follow-up
   thresholds (14 days after applying, 7 days after an OA, 5 days after
   an interview) — configurable in `backend/app/config.py`.
3. **Funnel analytics** (`app/services/analytics.py`): response rate,
   interview rate, offer rate, and response rate broken down by source
   (referral vs LinkedIn vs cold application) — the kind of thing a
   product analytics dashboard would show, just applied to your own
   job search.

## Running it without Docker

Requires Python 3.10+ and Node 18+. Uses SQLite by default, so there's
no separate database server to install or configure.

**1. Backend** (in one terminal):

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # defaults are fine for local dev
python init_db.py                # creates tracker.db (SQLite) with all tables

python run.py                    # starts the API on http://localhost:5000
```

**2. Frontend** (in a second terminal):

```bash
cd frontend
npm install
npm run dev                      # starts the app on http://localhost:5173
```

Open http://localhost:5173, register an account, and start adding
applications. The Vite dev server proxies `/api/*` requests to
`http://localhost:5000` automatically (see `vite.config.js`), so you
don't need to configure CORS URLs manually for local dev.

If you ever want to switch to Postgres (e.g. before deploying this
somewhere), set `DATABASE_URL` in `backend/.env` to a
`postgresql://...` URI and use `flask db init/migrate/upgrade`
(via Flask-Migrate) instead of `init_db.py`, so you get proper
migration history.

## Running it with Docker (alternative)

If you'd rather not install Python/Node locally, or want it running
as production-like as possible:

```bash
cp backend/.env.example backend/.env
```

Then uncomment the `DATABASE_URL=postgresql://...` line in
`backend/.env` (it's commented out by default so the non-Docker path
above uses SQLite instead).

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:5000

First-time DB setup (Docker uses Postgres, so it needs migrations
rather than `init_db.py`):

```bash
docker compose exec backend flask db init
docker compose exec backend flask db migrate -m "initial schema"
docker compose exec backend flask db upgrade
```

## Running backend tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/
```

## API Reference

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | `{email, password}` → JWT |
| POST | `/api/auth/login` | `{email, password}` → JWT |

### Applications (all require `Authorization: Bearer <token>`)
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/applications` | list, optional `?status=` and `?overdue_only=true` |
| POST | `/api/applications` | create — `{company, role, job_url?, source?, salary_range?, applied_date?, notes?}` |
| PATCH | `/api/applications/<id>` | update fields and/or `{status}` (logs a status-history row on change) |
| DELETE | `/api/applications/<id>` | delete |
| GET | `/api/applications/<id>/history` | full status-change timeline |

### Analytics
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/analytics/overview` | response rate, interview rate, offer rate, avg. days to first response, breakdown by source |

## Data model

```
User ──< Application ──< StatusHistory
```

`Application.status` is the current state; `StatusHistory` is an
append-only log of every transition, which is what powers the
analytics without needing to reconstruct history from anywhere else.

## Ideas for extending this further

- **Email reminders**: a scheduled job (cron or Celery beat) that
  emails you a daily digest of overdue follow-ups
- **Browser extension**: auto-fill the "add application" form from a
  LinkedIn/Indeed job posting page
- **Resume-to-role matching**: score how well your resume matches a
  pasted job description using simple keyword/embedding similarity
- **Public stats sharing**: an opt-in shareable read-only link to your
  funnel stats — a nice touch for a demo video
