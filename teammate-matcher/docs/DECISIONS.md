# Decisions

Record choices that deviate from, or fill gaps in, the specification.

## Phase 0

- **Project root is `teammate-matcher/`** inside the existing `challenge` git repository.
  All commands in the README run from that folder.
- **SQLite schema creation:** use `Base.metadata.create_all` on startup. Alembic is not used,
  as allowed by the spec. A prototype reset is `python -m app.seed --reset` or
  `docker compose down -v`.
- **JWT secret is shared on purpose.** `.env.example` and `docker-compose.yml` contain
  `otc-ideaspring-demo-secret-2026`. The app logs a warning outside development instead of
  refusing to start. This is a deliberate hackathon-prototype trade-off: the spec's
  one-command Docker goal conflicts with the production startup guard. A real deployment
  must generate a secret and restore the guard.
- **Non-root frontend image:** use `nginxinc/nginx-unprivileged:1.27-alpine` on port 8080
  instead of root-run `nginx:alpine` on port 80, to satisfy the non-root container rule.
- **Seed IDs:** fixed, literal v4-formatted UUID constants so demo links and accounts are stable.
- **Password hashing:** use the `bcrypt` package directly (not `passlib[bcrypt]`) to avoid
  passlib/bcrypt 4.x incompatibilities.
- **Rate limiting:** in-memory sliding window, disabled in tests via `RATE_LIMIT_ENABLED=false`.
  Production would use a shared store such as Redis.
- **Browse filter semantics:** selected skills are OR-ed; selected project types are OR-ed;
  hours buckets match any open slot. `GET /projects` returns a JSON array and honors
  `limit`/`offset`.
- **Wireframes:** the five images were not present when Phase 0 was built. The UI follows the
  written screen requirements; `docs/wireframes/README.md` lists the expected filenames.

## Phase 1

- **Tests run inside the backend image.** `tests/` and `pytest.ini` are copied into the image
  so `docker compose exec backend pytest -q` works. `pytest.ini` sets `pythonpath = .` and
  disables the cache (the image runs as a non-root user with a read-only `/app`).
- **Seed slot IDs are random UUIDv4.** Users, skills, projects, and applications use fixed
  v4-formatted UUIDs so demo links are stable. Role-slot IDs are generated fresh; nothing in
  the demo links to a slot directly.
- **All seeded accounts share the password `demo1234`.** They also share one bcrypt hash to keep
  seeding fast. This is demo data only.
- **Swagger CSP relaxation.** `/api/docs` gets `unsafe-inline` and `cdn.jsdelivr.net` in its
  own CSP so FastAPI's default Swagger UI can load. Every other response keeps the strict
  self-only policy.
- **Seed is skipped when the database is non-empty.** `--if-empty` is therefore the default;
  `--reset` drops and recreates all tables.

## Phase 2

- **`compute_gap` takes a small `GapProject` dataclass**, not an ORM project, so the matching
  module stays pure and unit-testable. Routers build the dataclass from loaded relationships.
- **Browse hides closed projects but shows full ones.** A full project is still readable at its
  detail URL; it simply has zero open roles. Closed projects are excluded from browse.
- **Skills and hours filters must match the same open slot.** A project is not returned if one
  slot matches the skill and a different slot matches the hours bucket.
- **Hours buckets overlap at 20.** `11-20` is 11-20 and `20+` is 20-40; a 20-hour slot matches
  both. The wireframe labels imply this overlap, so it is kept rather than guessed away.
- **`full` is a derived status.** Owners can set `active` or `closed` only; `full` is set by the
  accept flow (Phase 3) and by the seed. Role slots cannot be set to `filled` manually.
- **Adding a role enforces the same team-size rule as creation:** total slots + owner must stay
  within `max_members` (409 otherwise).
- **Project detail exposes `is_owner`, per-slot `my_match`, and per-slot
  `my_application_status`** so the frontend can hide/disable the Quick Apply form without extra
  requests.
- **Recommended considers only `active` projects** and excludes any slot the user has already
  applied to (including withdrawn applications), because the unique application constraint
  prevents re-applying to the same slot.

## Phase 3

- **The application score is frozen at apply time.** `score` and `breakdown` are stored on the
  application row. Browse/detail/recommended recompute live scores for the current user.
- **Accept returns the updated incoming application (200), not the whole project.** The frontend
  refetches the project after accepting. Withdraw also returns the updated application.
- **The owner applicant list includes every status** (pending/accepted/declined/withdrawn),
  sorted by score descending. The UI shows Accept/Decline only for pending rows.
- **Auto-decline is scoped to the same role slot**, exactly as specified. Pending applications
  to other slots of the project are untouched.
- **Concurrency on SQLite:** there are no row locks. The accept flow re-checks
  `pending` + `open` + team size inside the request, and the `ProjectMember` composite primary
  key plus `UniqueConstraint(role_slot_id, applicant_id)` prevent duplicate rows. A losing
  concurrent request gets 409.
- **Withdrawing another user's application returns 404**, not 403, so the endpoint does not
  reveal that the application exists.
- **`GET /roles/{id}/match` returns 409 for the project owner and for non-open slots.** It is a
  read-only preview; apply stores the same computation.

## Phase 4

- **Added `GET /projects/mine`.** The "Projects I Lead" screen needs the owner's projects
  including closed ones, which the browse endpoint deliberately hides. The endpoint is
  owner-scoped and returns the same card shape as browse.
- **JWT is stored in `localStorage`.** Simple for a prototype and survives refresh. The app
  renders all user text as text, uses a strict CSP, and never uses `dangerouslySetInnerHTML`.
  A production app would prefer an HttpOnly cookie plus CSRF protection.
- **A 401 from any API call clears the token and emits a `tm:unauthorized` event.** The auth
  context listens and drops the user, so protected routes redirect to the landing page.
- **Search lives in both the navbar and the Browse header.** Both write the `q` query
  parameter, so the URL remains the source of truth and results are server-filtered.
- **TanStack Query invalidation** after mutations refreshes the affected project, applications,
  recommended list, and browse cards rather than relying on manual state patches.
- **Browser verification uses Playwright with the system Chromium** (`/usr/bin/chromium`) because
  the cached browser revision did not match the npm package. The scripts live outside the repo;
  the verified flows are listed in `STATUS.md`.

## Phase 5

- **Closed projects block apply and accept.** Closing a project does not rewrite its slots, so
  the apply and accept endpoints now check `project.status` as well as the slot status. The detail
  UI shows "This project is closed" instead of the apply form.
- **Role categories have explicit display labels.** `Ui Ux Design` became `UI/UX Design` and
  similar cases are mapped in `frontend/src/lib/format.ts` rather than guessed from underscores.
- **Screenshots are generated from the seeded accounts, not from mutated demo data.** The capture
  script logs in as Lina for browse/detail/profile and as Aisha for My Projects.
- **`scripts/smoke.sh` needs `python3` on the host** to extract the login token without adding a
  `jq` dependency.
- **The demo's `full` transition uses Esports Tournament App.** Its Frontend slot is seeded as
  accepted, leaving one Backend slot; accepting the demo student reaches `max_members` and closes
  the last slot, so the project becomes `full` during the walkthrough.
- **Final verification:** clean `docker compose build --no-cache`, `down -v`, `up -d`, 69 backend
  tests, the smoke script, and the Playwright demo flow (including the full transition) all pass.
- **Skill names use SQLite `NOCASE` collation** so the unique constraint is case-insensitive at
  the database level, not just in the endpoint's duplicate check. This is SQLite-specific and
  acceptable for the prototype.
- **`/docs` redirects to `/api/docs`** so both the spec's `/docs` path and the proxied API path
  work through nginx.







## Visual refresh

Added `@fontsource-variable/bricolage-grotesque` and `@fontsource-variable/figtree` (self-hosted fonts, no external requests). Brand colour changed from indigo to pine green, amber is reserved for match scores, and the neutral grey scale is tinted. Match scores now render as a `ScoreRing` component.
