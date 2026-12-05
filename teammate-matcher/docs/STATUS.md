# Status

Last updated: Phase 3.

## Implemented

- Repository skeleton, FastAPI app factory, `GET /api/health`.
- React + Vite + TypeScript shell with routing, shared navbar, placeholder screens.
- Docker Compose stack (backend + frontend + named SQLite volume), dev override.
- Security headers and SPA proxy in nginx.
- Documentation skeletons and this status file.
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
- Swagger UI at `/api/docs` with a docs-only relaxed CSP.
- 67 passing tests covering auth, profiles, skills, seed, matching, projects, browse,
  recommendations, applications, and the full authorization matrix.

## Planned

- Phase 4: full frontend screens wired to the API.
- Phase 5: polish, responsive/accessibility pass, final docs, smoke script.
- Stretch: messages, suggested teammates, email-domain restriction.
