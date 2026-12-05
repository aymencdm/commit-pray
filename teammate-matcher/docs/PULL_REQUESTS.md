# Pull Requests

Both pull requests were authored by **[@chrollo12Dz](https://github.com/chrollo12Dz)** and merged
into `main` on the `aymencdm/commit-pray` repository.

| # | Title | Branch | State | Merged | Link |
|---|---|---|---|---|---|
| 1 | Feat/teal theme and logo | `feat/teal-theme-and-logo` → `main` | MERGED | 2026-12-05 12:53 | [PR #1](https://github.com/aymencdm/commit-pray/pull/1) |
| 2 | Make top navigation links colored buttons | `feat/colored-nav-buttons` → `main` | MERGED | 2026-12-05 13:19 | [PR #2](https://github.com/aymencdm/commit-pray/pull/2) |

## PR #1 — Feat/teal theme and logo

- **Author:** `chrollo12Dz`
- **State:** Merged
- **Base:** `main`
- **Merge commit:** `748bd85`
- **Commits:**
  - `edf75e7` — Restyle frontend with teal-to-sky theme
  - `fe71611` — Add new logo mark and favicon
- **Files changed:**
  - `teammate-matcher/frontend/index.html`
  - `teammate-matcher/frontend/public/favicon.svg`
  - `teammate-matcher/frontend/src/components/Logo.tsx`
  - `teammate-matcher/frontend/src/components/Navbar.tsx`
  - `teammate-matcher/frontend/src/index.css`
  - `teammate-matcher/frontend/tailwind.config.js`
- **Summary:** Replaced the indigo/slate theme with a teal-to-sky palette, added the new logo
  mark, and added the favicon.

## PR #2 — Make top navigation links colored buttons

- **Author:** `chrollo12Dz`
- **State:** Merged
- **Base:** `main`
- **Merge commit:** `f9ce666`
- **Commit:** `a34e4d4` — Make top navigation links colored buttons
- **Files changed:**
  - `teammate-matcher/frontend/src/components/Navbar.tsx`
- **Description:**
  > Each nav link gets its own color: a soft tinted button when idle and a solid gradient with glow
  > when active. Same padding and text size, with the outline drawn inset so the layout does not
  > shift.
- **Summary:** Browse uses teal, My Projects sky, Profile violet, and the admin-only Admin link
  amber. Active links use a solid gradient with a glow.

## Integration status

Both PRs are included in the current `main` branch. PR #1 was merged first; PR #2 was merged after
the admin-panel work and rebased on top of it, so the admin-only **Admin** navigation link is
preserved and uses the new amber colored-button style.
