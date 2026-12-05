import { Link, NavLink } from "react-router-dom";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  `rounded-lg px-3 py-2 text-sm font-medium transition ${
    isActive ? "bg-brand-50 text-brand-700" : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
  }`;

export default function Navbar() {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-4 px-4">
        <Link to="/projects" className="flex items-center gap-2" aria-label="Teammate Matcher home">
          <span className="grid h-9 w-9 place-items-center rounded-xl bg-brand-600 text-sm font-bold text-white">
            TM
          </span>
          <span className="hidden text-base font-bold tracking-tight text-slate-900 sm:block">
            Teammate Matcher
          </span>
        </Link>

        <nav className="hidden items-center gap-1 md:flex" aria-label="Main navigation">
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

        <div className="flex items-center gap-2">
          <Link to="/projects/new" className="btn-secondary hidden sm:inline-flex">
            + Post Project
          </Link>
          <Link to="/" className="btn-primary">
            Sign in
          </Link>
        </div>
      </div>
    </header>
  );
}
