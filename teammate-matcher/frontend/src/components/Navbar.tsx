import Logo from "./Logo";
import { useEffect, useState, type FormEvent } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { initials } from "../lib/format";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  `rounded-lg px-3 py-2 text-sm font-medium transition ${
    isActive ? "bg-brand-100 text-brand-700" : "text-slate-600 hover:bg-brand-50 hover:text-brand-700"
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
              <NavLink to="/projects" className={navLinkClass}>
                Browse
              </NavLink>
              <NavLink to="/my" className={navLinkClass}>
                My Projects
              </NavLink>
              <NavLink to="/profile" className={navLinkClass}>
                Profile
              </NavLink>
              {user.role === "admin" ? (
                <NavLink to="/admin" className={navLinkClass}>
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
            <NavLink to="/projects" className={navLinkClass}>
              Browse
            </NavLink>
            <NavLink to="/my" className={navLinkClass}>
              My Projects
            </NavLink>
            <NavLink to="/profile" className={navLinkClass}>
              Profile
            </NavLink>
            {user.role === "admin" ? (
              <NavLink to="/admin" className={navLinkClass}>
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
