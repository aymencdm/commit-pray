# Teammate Matcher

A prototype for the OTC IdeaSprint, Challenge 02: **Finding the Right Team for a Project**.

Students post projects with open role slots, applicants apply to a role, and the platform shows
an explainable match score plus a team gap analysis.

## Run with Docker (recommended)

```bash
cd teammate-matcher
cp .env.example .env
docker compose up --build
```

Open <http://localhost:8080>. The API is served under `/api` (health: `/api/health`,
Swagger: <http://localhost:8080/api/docs>).

Reset everything, including the SQLite volume:

```bash
docker compose down -v
```

## Development with hot reload

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

Open <http://localhost:5173>. The Vite dev server proxies `/api` to the backend.

## Local run (without Docker)

Backend (Python 3.12):

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Tests

```bash
cd backend
python -m pytest -q
```

## Demo accounts

All seeded accounts use the password `demo1234`.

| Account | Role |
|---|---|
| `demo@otc.dev` | Guest / demo student (empty profile, use this to try the flow) |
| `lead@otc.dev` | Aisha Rahman, leads Campus Ride Share and Esports Tournament App |

The seed runs automatically on an empty database in Docker. Reset it with
`docker compose down -v` or `python -m app.seed --reset`.

## Project layout

- `backend/` — FastAPI, SQLAlchemy, matching engine, seed script, tests.
- `frontend/` — React + Vite + TypeScript + Tailwind.
- `docs/` — problem statement, status, decisions, demo script, wireframes.
- `scripts/smoke.sh` — endpoint smoke test (completed in Phase 5).

## Status

See `docs/STATUS.md`. Phase 0 (skeleton + Docker) is the current state.
