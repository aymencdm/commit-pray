import Logo from "./Logo";
import { useEffect, useState, type FormEvent } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { initials } from "../lib/format";

// Each nav button has its own color: soft tint when idle, solid gradient when active.
// (Full class names are written out so Tailwind can detect them.)
const NAV_COLORS = {
  teal: {
    idle: "bg-teal-50 text-teal-700 ring-teal-200 hover:bg-teal-100",
    active: "bg-gradient-to-r from-teal-600 to-emerald-500 text-white ring-transparent shadow-md shadow-teal-600/30",
  },
  sky: {
    idle: "bg-sky-50 text-sky-700 ring-sky-200 hover:bg-sky-100",
    active: "bg-gradient-to-r from-sky-600 to-cyan-500 text-white ring-transparent shadow-md shadow-sky-600/30",
  },
  violet: {
    idle: "bg-violet-50 text-violet-700 ring-violet-200 hover:bg-violet-100",
    active: "bg-gradient-to-r from-violet-600 to-fuchsia-500 text-white ring-transparent shadow-md shadow-violet-600/30",
  },
  amber: {
    idle: "bg-amber-50 text-amber-700 ring-amber-200 hover:bg-amber-100",
    active: "bg-gradient-to-r from-amber-500 to-orange-500 text-white ring-transparent shadow-md shadow-amber-500/30",
  },
} as const;

const navLinkClass =
  (color: keyof typeof NAV_COLORS) =>
  ({ isActive }: { isActive: boolean }) =>
    `rounded-xl px-3 py-2 text-sm font-medium ring-1 ring-inset transition duration-150 ${
      isActive ? NAV_COLORS[color].active : NAV_COLORS[color].idle
    }`;

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [search, setSearch] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    setSearch(params.get("q") ?? "");
    setMenuOpen(false);
  }, [location.pathname, location.search]);

  function submitSearch(event: FormEvent) {
    event.preventDefault();
    const trimmed = search.trim();
    navigate(trimmed ? `/projects?q=${encodeURIComponent(trimmed)}` : "/projects");
  }

  function handleLogout() {
    logout();
    navigate("/");
  }

  return (
    <header className="sticky top-0 z-30 border-b border-brand-100 bg-white/80 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4">
        <Link to={user ? "/projects" : "/"} className="flex items-center gap-2" aria-label="Teammate Matcher home">
          <Logo className="h-9 w-9 rounded-xl shadow-md shadow-brand-600/30" />
          <span className="hidden text-base font-bold tracking-tight text-slate-900 sm:block">
            Teammate Matcher
          </span>
        </Link>

        {user ? (
          <>
            <nav className="ml-2 hidden items-center gap-1 md:flex" aria-label="Main navigation">
              <NavLink to="/projects" className={navLinkClass("teal")}>
                Browse
              </NavLink>
              <NavLink to="/my" className={navLinkClass("sky")}>
                My Projects
              </NavLink>
              <NavLink to="/profile" className={navLinkClass("violet")}>
                Profile
              </NavLink>
              {user.role === "admin" ? (
                <NavLink to="/admin" className={navLinkClass("amber")}>
                  Admin
                </NavLink>
              ) : null}
            </nav>

            <form onSubmit={submitSearch} className="ml-auto hidden max-w-xs flex-1 sm:block" role="search">
              <label className="sr-only" htmlFor="navbar-search">
                Search projects
              </label>
              <input
                id="navbar-search"
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search projects…"
                className="input py-1.5"
              />
            </form>

            <Link to="/projects/new" className="btn-secondary hidden sm:inline-flex">
              + Post Project
            </Link>

            <div className="hidden items-center gap-2 md:flex">
              <span
                className="grid h-9 w-9 place-items-center rounded-full bg-gradient-to-br from-brand-100 to-accent-400/30 text-xs font-bold text-brand-800"
                title={user.name}
              >
                {initials(user.name)}
              </span>
              <button type="button" className="btn-secondary" onClick={handleLogout}>
                Logout
              </button>
            </div>

            <button
              type="button"
              className="btn-secondary ml-auto md:hidden"
              aria-expanded={menuOpen}
              aria-label="Toggle menu"
              onClick={() => setMenuOpen((open) => !open)}
            >
              ☰
            </button>
          </>
        ) : (
          <div className="ml-auto">
            <Link to="/" className="btn-primary">
              Sign in
            </Link>
          </div>
        )}
      </div>

      {user && menuOpen ? (
        <div className="border-t border-slate-200 bg-white px-4 py-3 md:hidden">
          <form onSubmit={submitSearch} className="mb-3" role="search">
            <label className="sr-only" htmlFor="mobile-search">
              Search projects
            </label>
            <input
              id="mobile-search"
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search projects…"
              className="input"
            />
          </form>
          <div className="flex flex-col gap-1">
            <NavLink to="/projects" className={navLinkClass("teal")}>
              Browse
            </NavLink>
            <NavLink to="/my" className={navLinkClass("sky")}>
              My Projects
            </NavLink>
            <NavLink to="/profile" className={navLinkClass("violet")}>
              Profile
            </NavLink>
            {user.role === "admin" ? (
              <NavLink to="/admin" className={navLinkClass("amber")}>
                Admin
              </NavLink>
            ) : null}
            <Link to="/projects/new" className="rounded-lg px-3 py-2 text-sm font-medium text-brand-700">
              + Post Project
            </Link>
            <button
              type="button"
              className="rounded-lg px-3 py-2 text-left text-sm font-medium text-red-600"
              onClick={handleLogout}
            >
              Logout
            </button>
          </div>
        </div>
      ) : null}
    </header>
  );
}
