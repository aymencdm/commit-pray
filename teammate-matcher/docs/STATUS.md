# Status

Last updated: Phase 5 (final prototype).

## Implemented

- Repository skeleton, FastAPI app factory, `GET /api/health`.
- Docker Compose stack (backend + frontend + named SQLite volume), dev override.
- Security headers and SPA proxy in nginx.
- Full SQLAlchemy data model (users, skill categories/subskills, projects, role slots, members,
  applications) with user UUID primary keys, decimal IDs for the other entities, roles, archive
  flags, enums, constraints, and cascades.
- Auth: signup, login by email or username, guest login, `/auth/me`; bcrypt hashing, HS256 JWTs,
  generic login errors, unique usernames, `student`/`admin` roles, archived-account blocking,
  in-memory auth rate limiting.
- Profiles: `GET/PUT /users/me`, skill-set and skill-category replacement, public profiles
  without email.
- Skills: list/search, admin-managed categories/subskills, case-insensitive custom skill creation,
  and category selection that expands to all subskills during matching.
- Seed script: 20 skills in 9 categories, 11 users (10 students + 1 admin), 15 projects
  (2-3 role slots each), 17 applications across all four statuses; fixed user UUIDs and fixed
  integer IDs for skills/projects/applications.
- Projects: create/read/update/delete with owner-only authorization, owner auto-membership,
  role slots, and the slot-count/team-size rules. Owners get a frontend edit page for project
  details, status, existing role slots, and adding roles.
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
  applications, duplicate/closed/own-project apply conflicts, closed-project guards, max-member
  guard, project `full` transitions, and cascade deletion of a project's slots/members/applications.
- Full frontend:
  - Landing/auth with Login/Signup tabs, inline errors, guest login, disabled forgot-password.
  - Shared responsive navbar with search, Post Project, profile, and logout.
  - Profile: avatar, basics, availability, weekly hours, skill categories, category-grouped
    subskill dropdown + custom tags, motivation cards, portfolio/GitHub links, save feedback.
  - Browse: filter sidebar (skills, hours, type), text search, match-score cards, profile panel,
    loading skeletons, empty and error states.
  - Project detail: team, gap analysis, role slots, Quick Role Apply with pitch counter,
    already-applied/owner/closed states, and the resulting match breakdown.
  - Edit Project: owner-only page for title/description/type/max members/status, role-slot
    editing, and adding roles.
  - My Projects & Applications: expandable applicant lists with accept/decline, application
    history with status badges and withdraw.
  - Post Project: dynamic role-slot rows with category, hours, and skills.
  - Admin panel: user search, managed/involved project dropdowns, create admin, archive/restore,
    delete, and category/subskill management.
  - Typed API client, auth context with token storage, protected/admin routes, TanStack Query, toasts.
- Swagger UI at `/api/docs` with a docs-only relaxed CSP.
- Phase 5 polish: explicit role-category labels, closed-project guards in both API and UI,
  mobile layout verified at 390px with no horizontal overflow, screenshots in `docs/screenshots/`,
  completed README/PROBLEM/DEMO_SCRIPT, and a 14-check `scripts/smoke.sh`.
- Verification: **80 passing backend tests**, a 14-check smoke script, and Playwright browser
  runs through the full demo (guest login → profile → browse/filter → apply → lead accept →
  project becomes full), the admin panel, and category selection, with zero console errors.

## Planned (stretch only, each needs separate approval)

- Messages: 1:1 conversation between lead and applicant, started from an application.
- Suggested teammates: rank `looking_for_team` users against a project's open slots.
- Email-domain restriction via environment variable.

## Known limitations

- SQLite and an in-memory rate limiter are prototype choices; production needs a shared store.
- JWT is stored in `localStorage`; production should use an HttpOnly cookie plus CSRF protection.
- No email verification, password reset, uploads, or messaging.
- Match scores are recomputed on read for browse/detail/recommended; no caching.
- The five original wireframe images were not provided; the UI follows the written requirements.
