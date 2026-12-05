import { useEffect, useState, type FormEvent } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { initials } from "../lib/format";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  `rounded-lg px-3 py-2 text-sm font-medium transition ${
    isActive ? "bg-white/15 text-white" : "text-slate-300 hover:bg-white/10 hover:text-white"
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
    <header className="sticky top-0 z-30 bg-slate-900/95 shadow-lg shadow-slate-900/10 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4">
        <Link to={user ? "/projects" : "/"} className="flex items-center gap-2" aria-label="Teammate Matcher home">
          <span className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-brand-400 to-brand-600 font-display text-sm font-extrabold text-white">
            TM
          </span>
          <span className="hidden font-display text-base font-bold tracking-tight text-white sm:block">
            Teammate Matcher
          </span>
        </Link>

        {user ? (
          <>
            <nav className="ml-2 hidden items-center gap-1 md:flex" aria-label="Main navigation">
              <NavLink to="/projects" className={navLinkClass}>
                Browse
              </NavLink>
              <NavLink to="/my" className={navLinkClass}>
                My Projects
              </NavLink>
              <NavLink to="/profile" className={navLinkClass}>
                Profile
              </NavLink>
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
                className="input border-white/10 bg-white/10 py-1.5 text-white placeholder:text-slate-400 focus:bg-white focus:text-slate-900"
              />
            </form>

            <Link to="/projects/new" className="btn-primary hidden bg-spark-400 text-slate-900 hover:bg-spark-500 sm:inline-flex">
              + Post Project
            </Link>

            <div className="hidden items-center gap-2 md:flex">
              <span
                className="grid h-9 w-9 place-items-center rounded-full bg-brand-100 text-xs font-bold text-brand-800"
                title={user.name}
              >
                {initials(user.name)}
              </span>
              <button type="button" className="rounded-xl px-3 py-2 text-sm font-semibold text-slate-300 transition hover:bg-white/10 hover:text-white" onClick={handleLogout}>
                Logout
              </button>
            </div>

            <button
              type="button"
              className="ml-auto rounded-xl border border-white/20 px-3 py-2 text-white md:hidden"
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
        <div className="border-t border-white/10 bg-slate-900 px-4 py-3 md:hidden">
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
            <NavLink to="/projects" className={navLinkClass}>
              Browse
            </NavLink>
            <NavLink to="/my" className={navLinkClass}>
              My Projects
            </NavLink>
            <NavLink to="/profile" className={navLinkClass}>
              Profile
            </NavLink>
            <Link to="/projects/new" className="rounded-lg px-3 py-2 text-sm font-medium text-spark-400">
              + Post Project
            </Link>
            <button
              type="button"
              className="rounded-lg px-3 py-2 text-left text-sm font-medium text-red-300"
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
