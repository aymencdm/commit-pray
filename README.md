# Teammate Matcher

A working prototype for the **OTC IdeaSprint, Challenge 02: "Finding the Right Team for a Project."**

Students post projects with specific open role slots. Other students apply to a role. The platform
computes an **explainable match score** for every applicant and shows project leads what their team
is still missing.

The application lives in [`teammate-matcher/`](teammate-matcher/).

![Browse projects](teammate-matcher/docs/screenshots/02-browse.png)

## Why it exists

Students have project ideas but cannot build them alone. Finding collaborators through friends and
scattered group chats makes it hard to compare skills, availability, and motivation. Teammate
Matcher makes the search structured:

- Project leads describe the project and the exact roles they still need.
- Students apply to a specific role with a short pitch.
- Every applicant gets a score with a human-readable explanation, not just a number.
- Leads see a gap analysis: which role categories and required skills the current team is missing.

The differentiator is the **explainable match engine plus team gap analysis**, not just a project
board.

## What works

- Signup, login by email or username, and one-click guest demo access.
- Student profiles with skills, weekly availability, motivations, and links.
- Project posting with dynamic role slots (category, required skills, hours/week).
- Server-side browse filters: text, skills, availability buckets, project type.
- Explainable match scores on browse cards, role slots, and applications.
- Team gap analysis.
- Apply / withdraw / accept / decline, including automatic decline of competing applicants.
- Project owners can edit project details, close/reopen the project, edit role slots, and add roles.
- Admin panel: create admin accounts, browse users, inspect managed/involved projects, archive,
  restore, or delete users.
- Admin-managed skill categories and subskills; students can select categories or individual
  subskills, and matching expands a category to all of its subskills.
- Responsive UI with loading, empty, and error states, plus toast feedback.

## Screens

| Landing / Auth | Browse |
|---|---|
| ![Landing](teammate-matcher/docs/screenshots/01-landing.png) | ![Browse](teammate-matcher/docs/screenshots/02-browse.png) |

| Project detail + Quick Apply | Profile |
|---|---|
| ![Project detail](teammate-matcher/docs/screenshots/03-project-detail.png) | ![Profile](teammate-matcher/docs/screenshots/04-profile.png) |

| My Projects & Applications | Mobile |
|---|---|
| ![My projects](teammate-matcher/docs/screenshots/05-my-projects.png) | ![Mobile](teammate-matcher/docs/screenshots/06-mobile-browse.png) |

| Admin panel |
|---|
| ![Admin panel](teammate-matcher/docs/screenshots/08-admin.png) |

## Architecture

```
Browser
  │
  ▼
nginx :8080
  ├── serves the built React SPA (try_files fallback to index.html)
  ├── adds security headers and a strict CSP
  └── proxies /api/* ──► FastAPI :8000
                            ├── routers/
                            │   ├── auth, users, skills
                            │   ├── projects, roles
                            │   └── applications, matches
                            ├── security.py      bcrypt, JWT, current-user dependency, rate limit
                            ├── matching.py      pure scoring + gap analysis (no DB access)
                            ├── schemas.py       strict Create/Update/Out Pydantic models
                            └── SQLAlchemy 2.0 ──► SQLite at /data/app.db (named Docker volume)
```

### Backend

- **FastAPI** application factory with CORS, routers, and `GET /api/health`.
- **SQLAlchemy 2.0** typed `Mapped[]` models. User IDs are UUIDs; skills, projects, role slots,
  and applications use auto-increment decimal IDs.
- **SQLite** for the prototype. Tables are created with `Base.metadata.create_all` on startup;
  Alembic is intentionally not used.
- **Auth**: bcrypt password hashing, HS256 JWT with a 60-minute expiry, `sub` = user UUID.
  Login accepts an email or username. Users have a `student` or `admin` role; archived accounts
  are blocked from login and authenticated requests.
- **Authorization is relationship-based for project actions**: owner-only routes check
  `project.owner_id`, not a global role. Other users' applications return 404 rather than leaking
  their existence. Admin-only routes require the `admin` role.
- **Matching** is a pure module so it can be unit-tested without a database.
- **Seed script** creates 20 skills across 9 categories, 11 users (10 students + 1 admin),
  15 projects, and 17 applications in all statuses. It runs only when the database is empty.

### Data model

| Entity | Purpose |
|---|---|
| `User` | Account: email, username, password hash, role (`student`/`admin`), archived flag, profile fields, guest flag |
| `SkillCategory` / `Skill` / `UserSkill` | Admin-managed taxonomy, subskills, and a student's selected subskills |
| `UserSkillCategory` | Categories a student selected; matching expands these to all their subskills |
| `Project` | Owner, title, description, type, max team size, status (`active` / `full` / `closed`) |
| `ProjectMember` | Team membership; the owner is inserted on project creation |
| `RoleSlot` / `RoleSlotSkill` | An open role with a category, required skills, hours/week, and status |
| `Application` | Applicant + role slot, pitch, link, status, stored score and breakdown; unique per slot/applicant |

Applications target a **role slot**, not a project. Accepting an application fills that slot, adds
the applicant as a member, auto-declines other pending applicants to the same slot, and marks the
project `full` when no open slots remain or the team reaches `max_members`.

### Matching engine

`backend/app/matching.py` is pure and unit-tested:

```
skills_score       = |user_skills ∩ required_skills| / |required_skills|   (1.0 if none required)
availability_score = min(1.0, user.weekly_hours / slot.hrs_per_week)
motivation_score   = 1.0 if project.type in user.motivations else 0.0

score = round(100 * (0.60 * skills + 0.25 * availability + 0.15 * motivation))
```

Every score returns the matched and missing skills, hours comparison, motivation flag, and a
plain-language explanation. Gap analysis reports open role categories and required skills not
covered by any current member.

### Frontend

- React 18 + Vite + TypeScript + Tailwind CSS.
- React Router for the six screens.
- TanStack Query for server state and mutation invalidation.
- A small typed `fetch` wrapper in `src/api/` with token handling.
- Auth context stores the JWT and protects routes.
- No heavy UI kit and no `dangerouslySetInnerHTML`; user text is always rendered as text.

## Repository layout

```
.
├── README.md                       # this file
└── teammate-matcher/
    ├── CLAUDE.md                   # original build brief
    ├── README.md                   # project-specific README
    ├── docker-compose.yml
    ├── docker-compose.dev.yml
    ├── .env.example
    ├── backend/
    │   ├── Dockerfile
    │   ├── requirements.txt
    │   ├── app/
    │   │   ├── main.py, config.py, db.py, models.py, schemas.py
    │   │   ├── security.py
    │   │   ├── matching.py
    │   │   ├── routers/
    │   │   └── seed.py
    │   └── tests/
    ├── frontend/
    │   ├── Dockerfile
    │   ├── nginx.conf
    │   └── src/
    │       ├── api/, auth/, components/, lib/, pages/
    │       ├── App.tsx, main.tsx, types.ts
    │       └── index.css
    ├── docs/
    │   ├── PROBLEM.md, STATUS.md, DECISIONS.md, DEMO_SCRIPT.md
    │   ├── screenshots/
    │   └── wireframes/
    └── scripts/smoke.sh
```

## Build and run with Docker (recommended)

Requirements: Docker with Compose.

```bash
cd teammate-matcher
cp .env.example .env
docker compose up --build
```

Open **<http://localhost:8080>**. Swagger UI is at **<http://localhost:8080/api/docs>**
(or `/docs`, which redirects there).

The backend seeds demo data automatically on an empty database. Reset everything, including the
SQLite volume:

```bash
docker compose down -v
```

Development mode with hot reload:

```bash
cd teammate-matcher
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

Open **<http://localhost:5173>**. Vite proxies `/api` to the backend container.

## Build and run without Docker

### Backend (Python 3.12)

```bash
cd teammate-matcher/backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Optional: seed demo data (also safe to run repeatedly; it skips non-empty DBs)
python -m app.seed --if-empty

uvicorn app.main:app --reload --port 8000
```

The API is at <http://localhost:8000>, Swagger at <http://localhost:8000/api/docs>.

Environment variables (all optional in development):

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./app.db` | SQLAlchemy database URL |
| `JWT_SECRET` | demo secret | JWT signing key; rotate for real deployments |
| `ALLOWED_ORIGINS` | `http://localhost:8080,http://localhost:5173` | CORS allowlist |
| `ENV` | `development` | `production` enables the shared-secret warning |
| `RATE_LIMIT_ENABLED` | `true` | In-memory auth rate limiting |

### Frontend (Node 22)

```bash
cd teammate-matcher/frontend
npm install
npm run dev
```

Open **<http://localhost:5173>**. The Vite dev server proxies `/api` to `http://localhost:8000`.

Production build (static files only):

```bash
npm run build
# output: dist/
```

The static build expects `/api` to be served by the same origin (nginx does this in Docker). For a
non-Docker production setup, put `dist/` behind a reverse proxy that forwards `/api` to FastAPI.

## Demo accounts

All student accounts use the password `demo1234`; the admin account uses `admin1234`. You can log
in with either the username or the email.

| Username | Email | Purpose |
|---|---|---|
| `demo` | `demo@otc.dev` | Guest / demo student. Empty profile, use this to try the full flow. |
| `aisha` | `lead@otc.dev` | Aisha Rahman. Leads Campus Ride Share and Esports Tournament App. |
| `lina` | `lina@otc.dev` | Filled profile with design + frontend skills. |
| `admin` | `admin@otc.dev` | **Admin** (password `admin1234`): users and skill taxonomy. |
| `omar`, `rania`, ... | `omar@otc.dev`, `rania@otc.dev`, ... | Other seeded students and applicants. |

## Tests and smoke checks

Backend tests (80 tests, including the authorization and accept-flow matrix):

```bash
# With Docker running:
cd teammate-matcher
docker compose exec backend pytest -q

# Or locally:
cd teammate-matcher/backend
python -m pytest -q
```

Smoke test against a running stack:

```bash
cd teammate-matcher
./scripts/smoke.sh
# BASE_URL=http://localhost:8080 ./scripts/smoke.sh
```

The smoke script checks health, demo login, current user, skills, skill categories, browse, my
projects, project detail, recommendations, my applications, admin login/users, Swagger, and the
`/docs` redirect.

## API overview

All routes are under `/api`. Full contract: <http://localhost:8080/api/docs>.

```
POST   /api/auth/signup | /login | /guest
GET    /api/auth/me

GET    /api/users/me
PUT    /api/users/me
PUT    /api/users/me/skills
PUT    /api/users/me/skill-categories
GET    /api/users/{id}

GET    /api/skills
POST   /api/skills
GET    /api/skill-categories

GET    /api/projects
GET    /api/projects/mine
POST   /api/projects
GET    /api/projects/{id}
PUT    /api/projects/{id}
DELETE /api/projects/{id}
POST   /api/projects/{id}/roles
PUT    /api/roles/{id}

POST   /api/roles/{id}/apply
GET    /api/roles/{id}/match
GET    /api/applications/mine
DELETE /api/applications/{id}
GET    /api/projects/{id}/applications
POST   /api/applications/{id}/accept
POST   /api/applications/{id}/decline

GET    /api/matches/recommended

GET    /api/admin/users
GET    /api/admin/users/{id}
POST   /api/admin/admins
POST   /api/admin/users/{id}/archive
POST   /api/admin/users/{id}/restore
DELETE /api/admin/users/{id}
POST   /api/admin/skill-categories
PUT    /api/admin/skill-categories/{id}
DELETE /api/admin/skill-categories/{id}
POST   /api/admin/skills
PUT    /api/admin/skills/{id}
DELETE /api/admin/skills/{id}
```

## Security notes

- bcrypt password hashing; passwords are never returned or logged.
- HS256 JWT, 60-minute expiry, `sub` = user UUID.
- Pydantic inputs use `extra="forbid"`; ownership, status, score, and `is_guest` are never
  client-settable.
- Owner-only routes check the project relationship; other users' applications return 404.
- Admin routes require the `admin` role. Admins cannot archive or delete themselves, and the last
  admin account cannot be archived or deleted.
- Archived users cannot log in or use an existing token.
- URLs are restricted to `http(s)`; all user text is rendered as text.
- CORS uses an explicit origin allowlist.
- nginx sends `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and a strict CSP.
- Containers run as non-root users.
- The `.env.example` JWT secret is a shared demo secret for the hackathon setup. **Rotate it for
  any real deployment.**

## Verification status

- `docker compose build --no-cache` succeeds.
- `docker compose up -d` reports the backend healthy and the frontend up.
- **80 backend tests pass.**
- **14 smoke checks pass.**
- Playwright browser runs verified:
  - guest login → profile → browse/filter → apply → lead accepts → project becomes `full`;
  - text search, project-type filter, and project creation;
  - admin panel: user project relationships, create admin, archive/restore, category/subskill CRUD;
  - student category selection and save;
  - Swagger UI renders;
  - mobile layout at 390px has no horizontal overflow.
- All browser runs reported **zero console errors**.

See [`teammate-matcher/docs/STATUS.md`](teammate-matcher/docs/STATUS.md) for the current
implemented/planned split.

## Known limitations

- SQLite and an in-memory rate limiter are prototype choices; production needs a shared store.
- JWT is stored in `localStorage`; production should use an HttpOnly cookie plus CSRF protection.
- No email verification, password reset, file uploads, or messaging.
- Match scores are recomputed on read for browse/detail/recommended; no caching.
- The five original wireframe images were not provided; the UI follows the written requirements.

## Planned (stretch only)

1. Messages between a lead and an applicant, started from an application.
2. Suggested teammates for a lead, ranking `looking_for_team` users against open slots.
3. University email-domain restriction via environment variable.

## Pull requests

Both upstream pull requests are merged into `main`:

| # | Title | Author | State | Link |
|---|---|---|---|---|
| 1 | Feat/teal theme and logo | `chrollo12Dz` | Merged | [PR #1](https://github.com/aymencdm/commit-pray/pull/1) |
| 2 | Make top navigation links colored buttons | `chrollo12Dz` | Merged | [PR #2](https://github.com/aymencdm/commit-pray/pull/2) |
| 3 | Add type-colored cards, animated match ring and page motion | `chrollo12Dz` | Merged | [PR #3](https://github.com/aymencdm/commit-pray/pull/3) |

See [Pull requests](teammate-matcher/docs/PULL_REQUESTS.md) for commit hashes, changed files, and
integration notes.

## More documentation

- [Problem statement](teammate-matcher/docs/PROBLEM.md)
- [Implemented vs planned](teammate-matcher/docs/STATUS.md)
- [Decisions and trade-offs](teammate-matcher/docs/DECISIONS.md)
- [3-4 minute demo script](teammate-matcher/docs/DEMO_SCRIPT.md)
- [Pull requests](teammate-matcher/docs/PULL_REQUESTS.md)
- [Project-specific README](teammate-matcher/README.md)
