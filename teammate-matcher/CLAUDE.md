# Teammate Matcher — Claude Code Master Prompt

> Usage: create the repo, copy the 5 wireframe images into `docs/wireframes/` (names below), save this file as `CLAUDE.md` in the repo root, then start Claude Code and say:
> **"Read CLAUDE.md and the wireframes, then enter plan mode. Propose your plan for Phase 0 and Phase 1 before writing code."**

---

## 1. Mission

Build **Teammate Matcher**, a working prototype for the **OTC IdeaSprint, Challenge 02: "Finding the Right Team for a Project."**

**Problem:** Students have project ideas but can't build them alone. They look for collaborators through friends and scattered social groups, which makes it hard to find people with compatible skills, availability, and motivation.

**Solution:** A platform where students post projects with specific open role slots, and other students apply to a role. The platform computes an **explainable match score** between each applicant and each role, and shows project leads what their team is still missing.

**Judging criteria (design for these):** problem understanding, originality, feasibility, teamwork, a clear explanation of what is implemented vs. planned, and a convincing demo. The **match engine with explanations and team gap analysis** is the differentiator. Do not treat it as decoration.

**Target users:** university students looking for teams for hackathons, class projects, startups, and research.

## 2. Working agreement

1. **Plan first.** Start in plan mode. Propose the file tree and the plan for each phase, wait for my approval, then build.
2. **Build in phases (section 12).** Finish and verify each phase before starting the next. Commit after every phase with a clear message.
3. **Verify by running.** After each phase, run the code, the tests, and the Docker build, and report the actual output. Never claim something works without running it.
4. **No invented scope.** Implement what is specified here. If something is ambiguous, pick the simplest reasonable option, record it in `docs/DECISIONS.md`, and keep going. Ask me only if you are truly blocked.
5. **Keep `docs/STATUS.md` current.** It has two sections, *Implemented* and *Planned*, and it feeds the final presentation. Update it at the end of every phase.
6. **Keep it simple and readable.** This is a prototype built by students who must be able to explain every file. Prefer clear code over clever abstractions. Add short comments only where the logic is not obvious (match scoring, accept flow, authorization checks).

## 3. Stack (fixed)

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2.0 (typed `Mapped[]` style), Pydantic v2, SQLite, Alembic **not** required (use `Base.metadata.create_all` on startup; note it in DECISIONS.md).
- **Auth:** JWT (HS256) via `PyJWT`; password hashing with `bcrypt` (or `passlib[bcrypt]`).
- **Frontend:** React 18 + Vite + TypeScript, React Router, TanStack Query, Tailwind CSS. Plain `fetch` wrapped in a small typed API client. No heavy UI kits.
- **Tests:** `pytest` + FastAPI `TestClient` with a temporary SQLite database.
- **Infra:** Docker + Docker Compose (section 11).
- Do not add other major dependencies without recording why in DECISIONS.md.

## 4. Repository layout

```
teammate-matcher/
├── CLAUDE.md                  # this file
├── README.md                  # run instructions (Docker and local), demo accounts
├── docker-compose.yml
├── docker-compose.dev.yml     # hot reload override
├── .env.example
├── .gitignore  .dockerignore
├── docs/
│   ├── wireframes/            # the 5 provided images
│   ├── PROBLEM.md             # problem, users, solution, differentiator (skeleton, section 13)
│   ├── STATUS.md              # implemented vs planned
│   ├── DECISIONS.md
│   └── DEMO_SCRIPT.md         # 3-4 minute walkthrough (section 13)
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py            # app factory, CORS, routers, /api/health
│   │   ├── config.py          # env settings (pydantic-settings)
│   │   ├── db.py              # engine, session, Base
│   │   ├── models.py
│   │   ├── schemas.py         # separate Create / Update / Out schemas
│   │   ├── security.py        # hashing, JWT, get_current_user
│   │   ├── matching.py        # pure functions, no DB access
│   │   ├── routers/           # auth, users, skills, projects, roles, applications, matches
│   │   └── seed.py            # python -m app.seed [--reset] [--if-empty]
│   └── tests/
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json  vite.config.ts  tailwind.config.js
    └── src/ (api/, components/, pages/, hooks/, types.ts, App.tsx)
```

## 5. Wireframes → screens

The 5 wireframes are in `docs/wireframes/` (view them all before planning):

| File | Screen |
|---|---|
| `01-my-projects-applications.jpg` | My Projects & Applications |
| `02-landing-auth.jpg` | Landing / Student Access |
| `03-profile.jpg` | My Profile |
| `04-project-detail.jpg` | Project detail + Quick Role Apply |
| `05-browse.jpg` | Browse projects |

Follow the layouts, but produce a **clean, modern, responsive UI**. Do not mimic the hand-drawn style.

**Fix these inconsistencies in the wireframes:**
- Use **one** navbar everywhere (when logged in): `Browse · My Projects · Profile · Logout` (+ `Messages` only if the stretch phase is built). The navbar also has the search box and **+ Post Project** button on Browse.
- Project types are one enum everywhere: `hackathon, class_project, startup, research`.
- Applications target a **role slot**, not a project.
- The "Applicant A" duplicate and the "Project Beta" placeholder text in wireframe 1 are sketch artifacts. Ignore them. Landing steps are numbered 1-2-3.
- Dashboard and Settings are **cut**. Browse is the home page after login.

**Screen requirements**

1. **Landing / Auth (`/`)**: split layout. Left: value pitch ("Find Your Project Dream Team", 3 steps: Connect, Share, Get Matched). Right: Student Access card with Login/Signup tabs, email + password, "Continue with university email", "Forgot password?" (visible but disabled with a tooltip, as it is out of scope), **Quick Demo / Guest Login** button, validation errors inline. Redirect to Browse when already authenticated.
2. **Browse (`/projects`)**: left filter sidebar (Skills, Availability hrs buckets 0-5 / 6-10 / 11-20 / 20+, Project Type), scrollable grid of project cards, right "My Profile / Skills" panel with an Edit Skills link. Each card: title, short description, role/skill tags, team size `3/5`, open role count, **your match score for the best-fitting open role**, and an Apply Now button that goes to the detail page. Search box filters by text. Filters are sent to the API as query params, so no client-side filtering. Show loading skeletons, an empty state, and an error state.
3. **Project detail (`/projects/:id`)**: left card with title, full description, type, current team (`2/4`) with member names, **gap analysis** ("Team still needs: UI/UX Design"), and open role slots (title, required skills, hrs/wk). Right **Quick Role Apply** panel: role select, pitch textarea (max 500 chars with counter), optional link, Submit. After submit, show the resulting **match score and breakdown**. Hide the form for the project's owner, show "You lead this project", and disable it if the user already applied to that slot.
4. **Profile (`/profile`)**: avatar (initials fallback; no uploads), name, major, availability status (`looking_for_team`, `open_to_offers`, `not_available`), **weekly hours available** (number, added to the wireframe because the matching needs it), skills tag selector (multi-select chips plus "Add Skill Tag +"), motivation multi-select cards (Hackathon, Class Project, Startup, Research), portfolio URL (optional), GitHub link, Save Profile with success/error feedback.
5. **My Projects & Applications (`/my`)**: *Projects I Lead*: each project with its open role count and status, expandable incoming applicants (name, role, score, pitch, link, match explanation, **Accept / Decline**). *My Applications*: rows with project, role, applied date, status badge (pending / accepted / declined / withdrawn), score, and a Withdraw button for pending ones. Also a **Post Project** form page (`/projects/new`) with dynamic role slot rows (title, category, skills, hrs/wk).

General UI rules: accessible (labels, focus states, keyboard usable), responsive down to mobile width, consistent empty/loading/error states, and toasts for mutations. Never use `dangerouslySetInnerHTML`.

## 6. Data model (SQLAlchemy)

**All primary keys are UUIDv4** (`uuid.uuid4`, SQLAlchemy `Uuid` type; stored as CHAR(32) on SQLite). Foreign keys are UUIDs. Path parameters are typed `uuid.UUID`, so malformed IDs return 422. The frontend treats IDs as opaque strings. All tables have `created_at` (UTC).

```
User            id, email (unique, lowercased), password_hash, name, major, avatar_url?,
                availability_status, weekly_hours (int, default 0), motivations (JSON list),
                portfolio_url?, github_url?, is_guest (bool)
Skill           id, name (unique, case-insensitive), is_custom (bool)
UserSkill       user_id, skill_id            (composite PK)
Project         id, owner_id, title, description, type, max_members (2-12),
                status (active|full|closed)
ProjectMember   project_id, user_id, role_slot_id?   (composite PK on project_id,user_id)
                # the owner is inserted as a member on creation
RoleSlot        id, project_id, title, category, hrs_per_week (1-40),
                status (open|filled|closed), filled_by_user_id?
RoleSlotSkill   role_slot_id, skill_id       (composite PK)
Application     id, role_slot_id, applicant_id, pitch (<=500), link?, 
                status (pending|accepted|declined|withdrawn),
                score (int 0-100), breakdown (JSON), 
                UNIQUE(role_slot_id, applicant_id)
Message         (stretch only) id, conversation_id, sender_id, body, created_at
```

**Enums**
- `type`: `hackathon, class_project, startup, research`
- `category` (role): `backend, frontend, fullstack, mobile, ui_ux_design, data_science, ml_ai, embedded_electronics, robotics_hardware, qa_testing, product_management, business_marketing, writing_content, other`
- `motivations` values match `type`.

## 7. Matching engine (`app/matching.py`, pure and unit-tested)

Weights live in constants at the top of the file.

```
skills_score       = |user_skills ∩ required_skills| / |required_skills|   (1.0 if the slot has none)
availability_score = min(1.0, user.weekly_hours / slot.hrs_per_week)
motivation_score   = 1.0 if project.type in user.motivations else 0.0
score = round(100 * (0.60*skills + 0.25*availability + 0.15*motivation))
```

`compute_match(user, slot, project)` returns:

```json
{ "score": 92,
  "skills_matched": ["Python","SQL"], "skills_missing": [],
  "availability_ok": true, "hours_needed": 10, "hours_available": 12,
  "motivation_ok": true,
  "explanation": "Covers 2/2 required skills, 12h/wk covers the 10h/wk needed, and you both want a hackathon." }
```

The explanation string is built from the real values. It must be human-readable and honest about gaps ("Missing: Figma").

**Gap analysis** `compute_gap(project)`: the categories of open slots and the required skills not covered by any current member's skills. Returned in `GET /projects/{id}` as `missing_categories` and `missing_skills`.

**Recommended** (`GET /matches/recommended`): top 10 open slots by score for the current user. Exclude own projects, filled/closed slots, and slots already applied to.

Scores for applications are computed **at apply time and stored**, then recomputed on read for Browse cards. Prototype scale, so no caching.

## 8. API contract

All routes are under `/api`. JSON in and out. Errors use `{ "detail": ... }` with correct status codes (401, 403, 404, 409, 422). Everything except `/health` and `/auth/*` requires `Authorization: Bearer <jwt>`.

```
GET    /health
POST   /auth/signup            {email,password,name,major?}      -> {access_token, user}
POST   /auth/login             {email,password}                  -> {access_token, user}
POST   /auth/guest                                               -> {access_token, user}  (seeded demo user)
GET    /auth/me

GET    /users/me
PUT    /users/me               name, major, availability_status, weekly_hours, motivations[],
                               portfolio_url, github_url
PUT    /users/me/skills        {skill_ids: [uuid]}  (replace set)
GET    /users/{id}             public profile (no email, no password_hash)

GET    /skills                 ?q=
POST   /skills                 {name}   (custom tag; dedupe case-insensitively, max 40 chars)

GET    /projects               ?q=&skills=<uuid,uuid>&hours=<bucket>&type=<t,t>&limit=&offset=
POST   /projects               {title,description,type,max_members,role_slots:[{title,category,skill_ids,hrs_per_week}]}
GET    /projects/{id}          detail + team + role slots + gap analysis + my_match per slot
PUT    /projects/{id}          owner only
DELETE /projects/{id}          owner only
POST   /projects/{id}/roles    owner only
PUT    /roles/{id}             owner only (edit / close)
GET    /projects/{id}/applications   owner only; sorted by score desc

POST   /roles/{id}/apply       {pitch, link?}
GET    /roles/{id}/match       breakdown for current user
GET    /applications/mine
DELETE /applications/{id}      applicant only; sets status=withdrawn (pending only)
POST   /applications/{id}/accept     owner only
POST   /applications/{id}/decline    owner only

GET    /matches/recommended
```

**Hours filter buckets:** `0-5`, `6-10`, `11-20`, `20+`, applied to role slots' `hrs_per_week`; a project matches if any open slot is in a selected bucket.

## 9. Business rules (must be enforced and tested)

- **Authorization is by relationship, not by a global role.** Owner-only routes check `project.owner_id == current_user.id`, otherwise **403**. Applicants only read or modify their own applications. Return **404** (not 403) when a resource the user should not know about doesn't exist for them.
- **Apply:** reject with 409 if the slot is not open, if the user already applied to that slot, or if the user owns the project. Pitch is required, 10-500 chars.
- **Accept (single DB transaction):** application must be `pending` and the slot `open`. Then set the application to `accepted`, mark the slot `filled` with `filled_by_user_id`, insert a `ProjectMember` (skip if already a member), auto-decline any other pending applications **to that slot**, and set the project to `full` if no open slots remain or the member count reached `max_members`. Concurrent double-accept must not create duplicates (constraint plus status check).
- **Decline:** only for `pending` applications.
- **Max members:** accepting must fail with 409 when the team is already at `max_members`.
- **Project creation:** the owner becomes a member automatically; at least 1 role slot; slot count + 1 must be ≤ `max_members`.
- **Deleting a project** cascades to slots, members, and applications.

## 10. Security requirements

This project's author is a security researcher, so treat this section as the bar, not a suggestion.

- Passwords: bcrypt, min length 8, never logged or returned. Emails lowercased and unique. Login failures return a generic message and use constant-time comparison.
- JWT: HS256, secret from env (**the app refuses to start in non-dev mode with the default secret**), 60-minute expiry, `sub` = user UUID.
- Pydantic: `extra="forbid"` on input schemas, separate Create/Update/Out schemas (no mass assignment, so `owner_id`, `score`, `status`, `is_guest` are never client-settable). Never return `password_hash`. Public user profiles exclude email.
- Validate URLs: `portfolio_url`, `github_url`, and application `link` must be `http(s)` only (blocks `javascript:` links). Cap string lengths everywhere. Render all user text as text, never HTML.
- CORS: explicit allowed origins from env, no wildcard with credentials.
- Parameterized queries only (use the ORM, no string-built SQL).
- Guest accounts: flagged `is_guest`, and `python -m app.seed --reset` restores the demo data. Guests cannot change password or email (there are no such endpoints anyway).
- Simple in-memory rate limit on `/auth/login`, `/auth/signup` and `/auth/guest` (e.g. 10 requests/minute/IP). Note in DECISIONS.md that production would use a shared store.
- nginx adds `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, and a restrictive `Content-Security-Policy` (self only; allow inline styles only if Tailwind requires it).
- Containers run as a non-root user. No secrets in the repo or images. `.env` is gitignored and `.env.example` is committed.
- Write **authorization tests**: a non-owner cannot read applicants, accept, decline, edit, or delete; a user cannot read or withdraw another user's application; an applicant cannot accept their own application.

## 11. Docker

**Goal:** `cp .env.example .env && docker compose up --build` gives a working app at `http://localhost:8080` with demo data.

`.env.example`:
```
JWT_SECRET=change-me-to-a-long-random-string
ALLOWED_ORIGINS=http://localhost:8080,http://localhost:5173
ENV=production
```

`backend/Dockerfile` (baseline):
```dockerfile
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
RUN useradd --create-home appuser && mkdir -p /data && chown appuser /data
USER appuser
EXPOSE 8000
CMD ["sh", "-c", "python -m app.seed --if-empty && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
```

`frontend/Dockerfile` (baseline, multi-stage):
```dockerfile
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
```

`frontend/nginx.conf` must: serve the SPA with `try_files $uri /index.html`, reverse-proxy `/api/` to `http://backend:8000`, set the security headers from section 10, and enable gzip.

`docker-compose.yml` (baseline):
```yaml
services:
  backend:
    build: ./backend
    environment:
      DATABASE_URL: sqlite:////data/app.db
      JWT_SECRET: ${JWT_SECRET:?set JWT_SECRET in .env}
      ALLOWED_ORIGINS: ${ALLOWED_ORIGINS}
      ENV: ${ENV:-production}
    volumes:
      - db_data:/data
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"]
      interval: 10s
      timeout: 3s
      retries: 5
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "8080:80"
    depends_on:
      backend:
        condition: service_healthy
    restart: unless-stopped

volumes:
  db_data:
```

`docker-compose.dev.yml` override for development: the backend mounts `./backend/app` and runs `uvicorn --reload`; the frontend runs `vite --host` on 5173 with a proxy for `/api`. Document the command in the README: `docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build`.

Requirements: images build cleanly from scratch, the SQLite DB persists in the named volume, the seed only runs when the DB is empty, `docker compose down -v` fully resets, and `.dockerignore` files exclude `node_modules`, `.venv`, `__pycache__`, `.git`, `.env`, and `*.db`.

## 12. Phases (verify and commit after each)

**Phase 0: Skeleton and Docker.** Repo layout, `/api/health`, React app shell with routing and the shared navbar, both Dockerfiles, compose, README skeleton, `.env.example`. *Done when:* `docker compose up --build` serves the app and health check is green.

**Phase 1: Backend core.** Models (UUIDv4), config, auth (signup, login, guest, me), profile and skills endpoints, seed script (**20 skills, 10 students, 15 projects with 2-3 role slots each, some applications in all statuses; fixed UUIDs; demo account `demo@otc.dev`**). Tests for auth and profile. *Done when:* tests pass and Swagger at `/docs` shows the contract.

**Phase 2: Projects, roles, matching.** Project CRUD, role slots, browse filters, `matching.py` with unit tests (edge cases: no required skills, zero hours, empty profile), gap analysis, recommended. *Done when:* tests pass and browse filtering matches the API contract.

**Phase 3: Applications.** Apply, mine, withdraw, applicants list, accept (transactional), decline, and all business rules plus **authorization tests**. *Done when:* every rule in section 9 has a passing test.

**Phase 4: Frontend screens.** Landing/Auth → Profile → Browse → Project detail + Quick Apply → My Projects & Applications → Post Project. Typed API client, auth context with token storage, protected routes. *Done when:* the full demo flow in `DEMO_SCRIPT.md` works in the browser under Docker.

**Phase 5: Polish and docs.** Empty/loading/error states, responsive pass, README (Docker and local run, demo accounts, screenshots), `PROBLEM.md`, `STATUS.md`, `DEMO_SCRIPT.md`, a `scripts/smoke.sh` that hits the main endpoints on a running stack. *Done when:* a fresh clone runs with two commands.

**Stretch (only after Phase 5, in this order, and each one separately approved):** (a) Messages: 1:1 conversation between lead and applicant, started from an application; (b) "Suggested teammates" for a project lead (rank users with `looking_for_team` against open slots); (c) email-domain restriction via env.

## 13. Docs deliverables

- **`docs/PROBLEM.md`:** sections *The problem*, *Who is affected*, *Why it matters*, *Our solution*, *What makes it different* (explainable matching, team gap analysis, motivation and availability as first-class signals), *Evidence* (placeholder for the student survey results; leave clear TODO markers, never invent data).
- **`docs/STATUS.md`:** *Implemented* and *Planned* lists, honest and current.
- **`docs/DEMO_SCRIPT.md`:** a 3-4 minute walkthrough with exact clicks and the seeded accounts: (1) guest login, (2) fill the profile and see the match panel, (3) browse and filter, (4) open a project, read the gap analysis, apply and see the score breakdown, (5) switch to the lead account, review applicants and accept one, (6) show the project become `full`.

## 14. Definition of done

- `docker compose up --build` works from a clean clone with only a `.env`.
- `pytest` passes, including authorization and accept-flow tests.
- No endpoint lets a user act on another user's resources.
- All IDs are UUIDv4 end to end.
- The match score always shows an explanation.
- `STATUS.md` matches reality.
- The end-of-work report lists what was built, what was verified (with the commands run), known limitations, and what remains planned.
