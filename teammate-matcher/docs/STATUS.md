# Status

Last updated: Phase 4.

## Implemented

- Repository skeleton, FastAPI app factory, `GET /api/health`.
- Docker Compose stack (backend + frontend + named SQLite volume), dev override.
- Security headers and SPA proxy in nginx.
- Full SQLAlchemy data model (users, skills, projects, role slots, members, applications)
  with UUID primary keys, enums, constraints, and cascades.
- Auth: signup, login, guest login, `/auth/me`; bcrypt hashing, HS256 JWTs,
  generic login errors, in-memory auth rate limiting.
- Profiles: `GET/PUT /users/me`, skill-set replacement, public profiles without email.
- Skills: list/search and case-insensitive custom skill creation.
- Seed script: 20 skills, 10 students, 15 projects (2-3 role slots each), 17 applications
  across all four statuses; fixed UUIDs for users/projects/skills/applications.
- Projects: create/read/update/delete with owner-only authorization, owner auto-membership,
  role slots, and the slot-count/team-size rules.
- Browse: text, skills, hours-bucket, and project-type filters, all server-side; cards include
  team size, open roles, skill tags, and the best-fitting open-role match score.
- Matching engine (`app/matching.py`): pure, weighted, explainable scores with unit tests for
  perfect, missing-skill, no-skill, zero-hour, and empty-profile cases.
- Gap analysis: missing role categories and required skills not covered by current members.
- Recommended: top 10 open slots, excluding own projects, filled/closed slots, and slots the
  user already applied to.
- Role slots: owner-only add/edit/close, with max-member enforcement.
- Applications: apply with stored score/breakdown, my applications, withdraw, owner applicant
  list sorted by score, accept (single transaction with auto-decline of competing applicants),
  and decline.
- Business rules: owner-only accept/decline, applicant-only withdraw, 404 for other users'
  applications, duplicate/closed/own-project apply conflicts, max-member guard, project
  `full` transitions, and cascade deletion of a project's slots/members/applications.
- Full frontend:
  - Landing/auth with Login/Signup tabs, inline errors, guest login, disabled forgot-password.
  - Shared responsive navbar with search, Post Project, profile, and logout.
  - Profile: avatar, basics, availability, weekly hours, skill chips + custom tags, motivation
    cards, portfolio/GitHub links, save feedback.
  - Browse: filter sidebar (skills, hours, type), text search, match-score cards, profile panel,
    loading skeletons, empty and error states.
  - Project detail: team, gap analysis, role slots, Quick Role Apply with pitch counter,
    already-applied/owner states, and the resulting match breakdown.
  - My Projects & Applications: expandable applicant lists with accept/decline, application
    history with status badges and withdraw.
  - Post Project: dynamic role-slot rows with category, hours, and skills.
  - Typed API client, auth context with token storage, protected routes, TanStack Query, toasts.
- Swagger UI at `/api/docs` with a docs-only relaxed CSP.
- 68 passing backend tests plus a Playwright browser pass through guest login → profile →
  browse → apply → lead accept, and through filters and project creation (zero console errors).

## Planned

- Phase 5: polish, responsive/accessibility pass, screenshots, final docs, smoke script.
- Stretch: messages, suggested teammates, email-domain restriction.
