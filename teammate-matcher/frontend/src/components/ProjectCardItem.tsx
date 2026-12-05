import { Link } from "react-router-dom";
import type { ProjectCard } from "../types";
import { PROJECT_TYPE_LABELS, scoreClasses } from "../lib/format";
import StatusBadge from "./StatusBadge";

export default function ProjectCardItem({ project }: { project: ProjectCard }) {
  return (
    <article className="card flex flex-col p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-wide text-brand-600">
            {PROJECT_TYPE_LABELS[project.type]}
          </p>
          <h2 className="mt-1 truncate text-lg font-bold text-slate-900">
            <Link to={`/projects/${project.id}`} className="hover:text-brand-700">
              {project.title}
            </Link>
          </h2>
        </div>
        {project.best_match ? (
          <div
            className={`grid h-14 w-14 shrink-0 place-items-center rounded-full border text-center ${scoreClasses(
              project.best_match.score,
            )}`}
            title={`Best match: ${project.best_match.role_title}`}
          >
            <span className="text-base font-black leading-none">{project.best_match.score}</span>
            <span className="text-[10px] font-semibold uppercase">match</span>
          </div>
        ) : null}
      </div>

      <p className="mt-2 line-clamp-3 text-sm text-slate-600">{project.description}</p>

      <div className="mt-3 flex flex-wrap gap-1.5">
        <StatusBadge status={project.status} />
        {project.open_roles.slice(0, 3).map((role) => (
          <span
            key={role}
            className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs font-medium text-slate-600"
          >
            {role}
          </span>
        ))}
        {project.skills.slice(0, 4).map((skill) => (
          <span
            key={skill}
            className="rounded-full border border-brand-100 bg-brand-50 px-2 py-0.5 text-xs font-medium text-brand-700"
          >
            {skill}
          </span>
        ))}
      </div>

      <div className="mt-auto flex flex-wrap items-center justify-between gap-2 pt-4">
        <p className="text-xs text-slate-500">
          Team {project.member_count}/{project.max_members} ·{" "}
          {project.open_role_count === 0
            ? "no open roles"
            : `${project.open_role_count} open role${project.open_role_count === 1 ? "" : "s"}`}
        </p>
        <Link to={`/projects/${project.id}`} className="btn-primary">
          {project.open_role_count === 0 ? "View project" : "Apply Now"}
        </Link>
      </div>
    </article>
  );
}
