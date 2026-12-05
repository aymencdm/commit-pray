# Demo Script

A 3-4 minute walkthrough. All seeded accounts use the password `demo1234`.

**Before you start:** run `docker compose up --build`, open <http://localhost:8080>, and make sure
the database is freshly seeded (`docker compose down -v && docker compose up -d` if needed).

## Accounts

- `demo` / `demo@otc.dev` — guest / demo student. Starts with an empty profile.
- `aisha` / `lead@otc.dev` — Aisha Rahman. Leads **Campus Ride Share** and **Esports Tournament App**.
- `admin` / `admin@otc.dev` / `admin1234` — admin account for the optional admin segment.

## 1. Guest login (15 seconds)

1. On the landing page, click **Quick Demo / Guest Login**.
2. You land on **Browse Projects** as the demo student.
3. Point out that Browse is the home page after login.

## 2. Fill the profile (45 seconds)

1. Click **Profile** in the navbar.
2. Set **Weekly hours available** to `12`.
3. Under **Skills**, add `Python`, `SQL`, and `Node.js` (use the dropdown and/or the custom tag
   input).
4. Under **What motivates you?**, select **Hackathon**, **Startup**, and **Class Project**.
5. Click **Save Profile** and wait for the "Profile saved." toast.
6. Point out that these are the three inputs to the match engine: skills, availability, motivation.

## 3. Browse and filter (30 seconds)

1. Click **Browse**.
2. Point out the match score on each card (the best-fitting open role for this student).
3. Type `ride` in the search box and click **Search** — only Campus Ride Share remains.
4. Clear the search. Tick **Hackathon** under Project type — only hackathon projects remain.
5. Clear the filter again.

## 4. Read the gap analysis and apply (60 seconds)

1. Open **Campus Ride Share**.
2. Show the team (`1/5`), the **Team still needs** panel (Backend, UI/UX Design, Mobile; missing
   Figma, UI/UX Design, Flutter), and the open role slots with their hours.
3. In **Quick Role Apply**, choose **Backend Developer**.
4. Write a pitch of at least 10 characters, for example:
   *"I can build the FastAPI backend and own the SQL data model."*
5. Click **Submit application**.
6. Point out the resulting **match score and breakdown**: Python and SQL matched, 12h/wk covers the
   10h/wk needed, and the startup motivation matches. The score should be **100**.
7. Go back to Browse and open **Esports Tournament App** (also led by Aisha). Show that the
   Frontend slot is already filled and the Backend slot is open.
8. Apply to **Backend Developer** there too (Node.js + SQL, 12h/wk, hackathon motivation → 100).

## 5. Switch to the lead and accept (60 seconds)

1. Click **Logout**.
2. Log in with `lead@otc.dev` / `demo1234`.
3. Click **My Projects**.
4. On **Campus Ride Share**, click **Review applicants**.
   - Show the applicant rows: name, role, score, pitch, link, and the match explanation.
   - Accept **Demo Student**. Note that other pending applicants to the same Backend slot are
     automatically declined.
5. On **Esports Tournament App**, click **Review applicants** and accept **Demo Student** on the
   Backend slot.

## 6. Show the project become full (20 seconds)

1. Open **Esports Tournament App** from My Projects or Browse.
2. The project is now **full**: the status badge says `Full`, the team is `3/3`, and both role
   slots are filled.
3. As the lead, the right panel shows "You lead this project". Log out and view the project as a
   guest (or open it in a private window) to see the applicant-facing "All roles are filled" panel.
4. Optionally open **Voice Notes App** to show another seeded `full` project.

## Optional admin segment (60-90 seconds)

1. Log out and log in as `admin` / `admin1234`.
2. Click **Admin** in the navbar.
3. Search for `omar`, click **View projects**, and show **Projects managed** vs **Projects
   involved in**.
4. Click **+ Create admin** to show admin-account creation.
5. Switch to **Skill taxonomy**, add a category and a subskill, then delete them.
6. Log in as a student, open **Profile**, select the new category, and save. Explain that matching
   expands a selected category to all of its subskills.

## Close (20 seconds)

- The differentiator is the **explainable match engine plus gap analysis**, not just a project board.
- Implemented: the full flow above, plus project posting, withdrawal, decline, and authorization
  checks. Planned: messaging, suggested teammates, and university-email restriction.
- Every score on screen comes with a reason; every owner-only action is enforced by relationship,
  not by a global role.
