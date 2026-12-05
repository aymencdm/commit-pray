# Teammate Matcher

A working prototype for the **OTC IdeaSprint, Challenge 02: "Finding the Right Team for a Project."**

Students post projects with specific open role slots. Other students apply to a role. The platform
computes an **explainable match score** for every applicant and shows project leads what their team
is still missing.

![Browse projects](docs/screenshots/02-browse.png)

## What works

- Signup, login by email or username, and one-click guest demo access.
- Student profiles with skills, weekly availability, and motivations.
- Project posting with dynamic role slots (category, required skills, hours/week).
- Server-side browse filters: text, skills, availability buckets, and project type.
- Explainable match scores for browse cards, role slots, and applications.
- Team gap analysis: missing role categories and uncovered skills.
- Apply / withdraw / accept / decline, including automatic decline of competing applicants.
- Project owners can edit project details, close/reopen the project, edit role slots, and add roles.
- Admin panel: create admins, inspect users and their managed/involved projects, archive, restore,
  or delete users.
- Admin-managed skill categories and subskills; students can select categories or individual
  subskills, and matching expands categories to all their subskills.
- Responsive UI with loading, empty, and error states, plus toast feedback.

## Quick start (Docker)

```bash
cd teammate-matcher
cp .env.example .env
docker compose up --build
```

Open **<http://localhost:8080>**. Swagger UI is at **<http://localhost:8080/api/docs>**.

The backend seeds demo data automatically when the database is empty. Reset everything with:

```bash
docker compose down -v
```

## Demo accounts

All student accounts use the password `demo1234`; the admin account uses `admin1234`. You can log
in with either the username or the email.

| Username | Email | Purpose |
|---|---|---|
| `demo` | `demo@otc.dev` | Guest / demo student. Empty profile, use this to try the full flow. |
| `aisha` | `lead@otc.dev` | Aisha Rahman. Leads Campus Ride Share and Esports Tournament App. |
| `lina` | `lina@otc.dev` | Filled profile with design + frontend skills (useful for match screenshots). |
| `admin` | `admin@otc.dev` | **Admin** (password `admin1234`): users and skill taxonomy. |
| `omar`, `rania`, ... | `omar@otc.dev`, `rania@otc.dev`, ... | Other seeded students and applicants. |

## Screens

| Landing / Auth | Browse |
|---|---|
| ![Landing](docs/screenshots/01-landing.png) | ![Browse](docs/screenshots/02-browse.png) |

| Project detail + Quick Apply | Profile |
|---|---|
| ![Project detail](docs/screenshots/03-project-detail.png) | ![Profile](docs/screenshots/04-profile.png) |

| My Projects & Applications | Mobile |
|---|---|
| ![My projects](docs/screenshots/05-my-projects.png) | ![Mobile](docs/screenshots/06-mobile-browse.png) |

| Admin panel |
|---|
| ![Admin panel](docs/screenshots/08-admin.png) |

## Development with hot reload

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

Open <http://localhost:5173>. Vite proxies `/api` to the backend.

## Local run (without Docker)

Backend (Python 3.12):

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed --if-empty
uvicorn app.main:app --reload --port 8000
```

Frontend (Node 22):

```bash
cd frontend
npm install
npm run dev
```

## Tests and smoke checks

Backend tests (80 tests):

```bash
docker compose exec backend pytest -q
# or, locally:
cd backend && python -m pytest -q
```

Smoke test against a running stack:

```bash
./scripts/smoke.sh
# optional: BASE_URL=http://localhost:8080 ./scripts/smoke.sh
```

## How the match score works

The pure engine lives in `backend/app/matching.py`:

```
skills_score       = |user_skills ∩ required_skills| / |required_skills|
availability_score = min(1.0, user.weekly_hours / slot.hrs_per_week)
motivation_score   = 1.0 if project.type in user.motivations else 0.0

score = round(100 * (0.60 * skills + 0.25 * availability + 0.15 * motivation))
```

Every score is returned with the actual matched/missing skills, hours, motivation flag, and a
human-readable explanation. Gap analysis reports open role categories and required skills that no
current member covers.

## API

All routes are under `/api`. The full contract is browsable at `/api/docs`. Highlights:

- `POST /api/auth/signup`, `/login`, `/guest`, `GET /auth/me`
- `GET/PUT /api/users/me`, `PUT /api/users/me/skills`, `PUT /api/users/me/skill-categories`
- `GET/POST /api/skills`, `GET /api/skill-categories`
- `GET/POST /api/projects`, `GET /api/projects/mine`, `GET/PUT/DELETE /api/projects/{id}`
- `POST /api/projects/{id}/roles`, `PUT /api/roles/{id}`
- `POST /api/roles/{id}/apply`, `GET /api/roles/{id}/match`
- `GET /api/applications/mine`, `DELETE /api/applications/{id}`
- `GET /api/projects/{id}/applications`, `POST /api/applications/{id}/accept|decline`
- `GET /api/matches/recommended`
- `GET /api/admin/users`, `GET /api/admin/users/{id}`, `POST /api/admin/admins`
- `POST /api/admin/users/{id}/archive|restore`, `DELETE /api/admin/users/{id}`
- Admin category/subskill CRUD under `/api/admin/skill-categories` and `/api/admin/skills`

## Project structure

```
teammate-matcher/
├── backend/app/
│   ├── main.py, config.py, db.py, models.py, schemas.py, security.py
│   ├── matching.py          # pure matching + gap analysis
│   ├── routers/             # auth, users, skills, projects, roles, applications, matches
│   └── seed.py              # 20 skills in 9 categories, 11 users, 15 projects, 17 applications
├── backend/tests/           # pytest + TestClient, temporary SQLite
├── frontend/src/
│   ├── api/                 # typed fetch client + endpoint functions
│   ├── auth/                # auth context and token storage
│   ├── components/          # navbar, cards, match panel, skill selector, states
│   ├── pages/               # landing, browse, detail, profile, my projects, new project
│   └── lib/format.ts        # labels, dates, score colors
├── docs/                    # problem, status, decisions, demo script, screenshots
└── scripts/smoke.sh
```

## Security notes

- bcrypt password hashing; passwords are never returned or logged.
- HS256 JWT with 60-minute expiry; `sub` is the user UUID.
- Pydantic input schemas use `extra="forbid"`; ownership and status fields are never client-settable.
- Owner-only routes check `project.owner_id`; other users' applications return 404.
- Admin routes require the `admin` role; archived accounts are blocked from login and requests.
  Admins cannot archive or delete themselves, and the last admin is protected.
- URLs are restricted to `http(s)`; all user text is rendered as text.
- nginx sends `nosniff`, `DENY`, `no-referrer`, and a strict CSP (Swagger's docs route has a
  docs-only relaxation).
- Containers run as non-root users.
- The JWT secret in `.env.example` is a shared demo secret. **Rotate it for any real deployment.**

## Pull requests

| # | Title | Author | State | Link |
|---|---|---|---|---|
| 1 | Feat/teal theme and logo | `chrollo12Dz` | Merged | [PR #1](https://github.com/aymencdm/commit-pray/pull/1) |
| 2 | Make top navigation links colored buttons | `chrollo12Dz` | Merged | [PR #2](https://github.com/aymencdm/commit-pray/pull/2) |
| 3 | Add type-colored cards, animated match ring and page motion | `chrollo12Dz` | Merged | [PR #3](https://github.com/aymencdm/commit-pray/pull/3) |

Details: [docs/PULL_REQUESTS.md](docs/PULL_REQUESTS.md).

## Docs

- [Problem statement](docs/PROBLEM.md)
- [Implemented vs planned](docs/STATUS.md)
- [Decisions and trade-offs](docs/DECISIONS.md)
- [3-4 minute demo script](docs/DEMO_SCRIPT.md)
- [Wireframe placeholders](docs/wireframes/README.md)

## Known limitations

- SQLite and an in-memory rate limiter are prototype choices; production needs a shared store.
- The JWT is kept in `localStorage` for demo simplicity; production should use an HttpOnly cookie.
- No email verification, password reset, file uploads, or messaging yet.
- Recommendations recompute scores on read (fine at prototype scale, no caching).
- The five original wireframe images were not provided; the UI follows the written requirements.
