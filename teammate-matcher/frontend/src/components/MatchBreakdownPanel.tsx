import type { MatchBreakdown } from "../types";
import { scoreClasses } from "../lib/format";

export default function MatchBreakdownPanel({
  match,
  title = "Match score",
}: {
  match: MatchBreakdown;
  title?: string;
}) {
  return (
    <section className="card p-4" aria-label={title}>
      <div className="flex items-center gap-3">
        <div
          className={`grid h-14 w-14 place-items-center rounded-full border text-lg font-black ${scoreClasses(
            match.score,
          )}`}
        >
          {match.score}
        </div>
        <div>
          <h3 className="text-sm font-bold text-slate-900">{title}</h3>
          <p className="text-xs text-slate-500">out of 100</p>
        </div>
      </div>

      <p className="mt-3 text-sm leading-relaxed text-slate-700">{match.explanation}</p>

      {match.skills_matched.length > 0 || match.skills_missing.length > 0 ? (
        <div className="mt-3 flex flex-wrap gap-1.5">
          {match.skills_matched.map((skill) => (
            <span
              key={`matched-${skill}`}
              className="rounded-full border border-emerald-200 bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700"
            >
              ✓ {skill}
            </span>
          ))}
          {match.skills_missing.map((skill) => (
            <span
              key={`missing-${skill}`}
              className="rounded-full border border-red-200 bg-red-50 px-2 py-0.5 text-xs font-medium text-red-700"
            >
              ✗ {skill}
            </span>
          ))}
        </div>
      ) : null}

      <dl className="mt-3 grid grid-cols-2 gap-2 text-xs text-slate-600">
        <div>
          <dt className="font-semibold text-slate-700">Availability</dt>
          <dd>
            {match.hours_available}h/wk vs {match.hours_needed}h/wk needed (
            {match.availability_ok ? "covered" : "short"})
          </dd>
        </div>
        <div>
          <dt className="font-semibold text-slate-700">Motivation</dt>
          <dd>{match.motivation_ok ? "Matches the project type" : "Different motivation"}</dd>
        </div>
      </dl>
    </section>
  );
}
