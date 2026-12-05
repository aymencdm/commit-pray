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
