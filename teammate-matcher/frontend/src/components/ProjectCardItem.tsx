import { Link } from "react-router-dom";
import type { ProjectCard } from "../types";
import { PROJECT_TYPE_LABELS, PROJECT_TYPE_STYLES } from "../lib/format";
import ScoreRing from "./ScoreRing";
import StatusBadge from "./StatusBadge";

export default function ProjectCardItem({ project }: { project: ProjectCard }) {
  return (
    <article className="card relative flex flex-col overflow-hidden p-5 hover:-translate-y-0.5 hover:shadow-lg hover:shadow-brand-900/10">
      <div className={`absolute inset-x-0 top-0 h-1 bg-gradient-to-r ${PROJECT_TYPE_STYLES[project.type].strip}`} />
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className={`text-xs font-semibold uppercase tracking-wide ${PROJECT_TYPE_STYLES[project.type].text}`}>
            {PROJECT_TYPE_LABELS[project.type]}
          </p>
          <h2 className="mt-1 truncate text-lg font-bold text-slate-900">
            <Link to={`/projects/${project.id}`} className="hover:text-brand-700">
              {project.title}
            </Link>
          </h2>
        </div>
        {project.best_match ? (
          <div title={`Best match: ${project.best_match.role_title}`}>
            <ScoreRing score={project.best_match.score} label="match" />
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
