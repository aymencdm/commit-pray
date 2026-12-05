# Status

Last updated: Phase 1.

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
- 24 passing tests covering auth, profiles, skills, rate limiting, and seed consistency.
- Swagger UI at `/api/docs` with a docs-only relaxed CSP.

## Planned

- Phase 2: project CRUD, role slots, browse filters, matching engine, gap analysis, recommended.
- Phase 3: applications, accept/decline flow, business rules, authorization tests.
- Phase 4: full frontend screens wired to the API.
- Phase 5: polish, responsive/accessibility pass, final docs, smoke script.
- Stretch: messages, suggested teammates, email-domain restriction.
