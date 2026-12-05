import { useEffect, useState, type FormEvent } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { useAuth } from "../auth/AuthContext";
import Avatar from "../components/Avatar";
import ProjectCardItem from "../components/ProjectCardItem";
import { EmptyState, ErrorState, LoadingSkeleton } from "../components/PageState";
import {
  HOUR_BUCKETS,
  PROJECT_TYPES,
  PROJECT_TYPE_LABELS,
} from "../lib/format";
import type { ProjectFilters } from "../types";

function toggleValue(list: string[], value: string): string[] {
  return list.includes(value) ? list.filter((item) => item !== value) : [...list, value];
}

export default function Browse() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const [searchInput, setSearchInput] = useState(searchParams.get("q") ?? "");

  const q = searchParams.get("q") ?? "";
  const selectedSkills = (searchParams.get("skills") ?? "").split(",").filter(Boolean);
  const selectedHours = (searchParams.get("hours") ?? "").split(",").filter(Boolean);
  const selectedTypes = (searchParams.get("type") ?? "").split(",").filter(Boolean);

  useEffect(() => {
    setSearchInput(q);
  }, [q]);

  const filters: ProjectFilters = {
    q: q || undefined,
    skills: selectedSkills.join(",") || undefined,
    hours: selectedHours.join(",") || undefined,
    type: selectedTypes.join(",") || undefined,
    limit: 50,
  };

  const projectsQuery = useQuery({
    queryKey: ["projects", filters],
    queryFn: () => api.listProjects(filters),
  });
  const skillsQuery = useQuery({
    queryKey: ["skills"],
    queryFn: () => api.listSkills(),
  });

  function setList(key: string, values: string[]) {
    const next = new URLSearchParams(searchParams);
    if (values.length > 0) {
      next.set(key, values.join(","));
    } else {
      next.delete(key);
    }
    setSearchParams(next, { replace: true });
  }

  function setQuery(value: string) {
    const next = new URLSearchParams(searchParams);
    if (value.trim()) {
      next.set("q", value.trim());
    } else {
      next.delete("q");
    }
    setSearchParams(next, { replace: true });
  }

  function handleSearch(event: FormEvent) {
    event.preventDefault();
    setQuery(searchInput);
  }

  function clearFilters() {
    setSearchParams({}, { replace: true });
    setSearchInput("");
  }

  const activeFilterCount =
    selectedSkills.length + selectedHours.length + selectedTypes.length + (q ? 1 : 0);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Browse Projects</h1>
          <p className="mt-1 text-sm text-slate-600">
            Find a team that matches your skills, time, and motivation.
          </p>
        </div>
        <form onSubmit={handleSearch} className="flex w-full gap-2 sm:max-w-sm" role="search">
          <label className="sr-only" htmlFor="browse-search">
            Search projects
          </label>
          <input
            id="browse-search"
            type="search"
            className="input"
            value={searchInput}
            onChange={(event) => setSearchInput(event.target.value)}
            placeholder="Search by title or description…"
          />
          <button type="submit" className="btn-secondary shrink-0">
            Search
          </button>
        </form>
      </div>

      <div className="grid gap-6 lg:grid-cols-[230px_1fr] xl:grid-cols-[230px_1fr_260px]">
        <aside className="card h-fit p-4" aria-label="Project filters">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wide text-slate-500">Filters</h2>
            {activeFilterCount > 0 ? (
              <button type="button" className="text-xs font-semibold text-brand-700" onClick={clearFilters}>
                Clear all
              </button>
            ) : null}
          </div>

          <fieldset className="mt-4">
            <legend className="mb-2 text-sm font-semibold text-slate-800">Skills</legend>
            <div className="max-h-56 space-y-1.5 overflow-y-auto pr-1">
              {(skillsQuery.data ?? []).map((skill) => (
                <label key={skill.id} className="flex items-center gap-2 text-sm text-slate-700">
                  <input
                    type="checkbox"
                    className="h-4 w-4 rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                    checked={selectedSkills.includes(String(skill.id))}
                    onChange={() => setList("skills", toggleValue(selectedSkills, String(skill.id)))}
                  />
                  {skill.name}
                </label>
              ))}
            </div>
          </fieldset>

          <fieldset className="mt-5">
            <legend className="mb-2 text-sm font-semibold text-slate-800">Availability (hrs/wk)</legend>
            <div className="space-y-1.5">
              {HOUR_BUCKETS.map((bucket) => (
                <label key={bucket} className="flex items-center gap-2 text-sm text-slate-700">
                  <input
                    type="checkbox"
                    className="h-4 w-4 rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                    checked={selectedHours.includes(bucket)}
                    onChange={() => setList("hours", toggleValue(selectedHours, bucket))}
                  />
                  {bucket}
                </label>
              ))}
            </div>
          </fieldset>

          <fieldset className="mt-5">
            <legend className="mb-2 text-sm font-semibold text-slate-800">Project type</legend>
            <div className="space-y-1.5">
              {PROJECT_TYPES.map((type) => (
                <label key={type} className="flex items-center gap-2 text-sm text-slate-700">
                  <input
                    type="checkbox"
                    className="h-4 w-4 rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                    checked={selectedTypes.includes(type)}
                    onChange={() => setList("type", toggleValue(selectedTypes, type))}
                  />
                  {PROJECT_TYPE_LABELS[type]}
                </label>
              ))}
            </div>
          </fieldset>
        </aside>

        <section aria-label="Projects">
          <div className="mb-3 flex items-center justify-between">
            <p className="text-sm text-slate-500">
              {projectsQuery.data ? `${projectsQuery.data.length} project${projectsQuery.data.length === 1 ? "" : "s"}` : "Loading…"}
            </p>
          </div>

          {projectsQuery.isLoading ? (
            <div className="grid gap-4 md:grid-cols-2">
              <LoadingSkeleton rows={2} />
              <LoadingSkeleton rows={2} />
            </div>
          ) : projectsQuery.isError ? (
            <ErrorState
              message="Could not load projects."
              onRetry={() => void projectsQuery.refetch()}
            />
          ) : projectsQuery.data && projectsQuery.data.length > 0 ? (
            <div className="grid gap-4 md:grid-cols-2">
              {projectsQuery.data.map((project) => (
                <ProjectCardItem key={project.id} project={project} />
              ))}
            </div>
          ) : (
            <EmptyState
              title="No projects match those filters"
              description="Try removing a filter or searching for a different topic."
              action={
                <button type="button" className="btn-secondary" onClick={clearFilters}>
                  Clear filters
                </button>
              }
            />
          )}
        </section>

        {user ? (
          <aside className="hidden h-fit xl:block">
            <div className="card p-5">
              <div className="flex items-center gap-3">
                <Avatar name={user.name} />
                <div className="min-w-0">
                  <p className="truncate text-sm font-bold text-slate-900">{user.name}</p>
                  <p className="truncate text-xs text-slate-500">{user.major || "Student"}</p>
                </div>
              </div>
              <dl className="mt-4 space-y-1 text-xs text-slate-600">
                <div className="flex justify-between gap-2">
                  <dt>Availability</dt>
                  <dd className="font-medium text-slate-800">{user.weekly_hours}h/wk</dd>
                </div>
                <div className="flex justify-between gap-2">
                  <dt>Skills</dt>
                  <dd className="font-medium text-slate-800">{user.skills.length}</dd>
                </div>
              </dl>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {user.skills.slice(0, 8).map((skill) => (
                  <span
                    key={skill.id}
                    className="rounded-full border border-brand-100 bg-brand-50 px-2 py-0.5 text-xs font-medium text-brand-700"
                  >
                    {skill.name}
                  </span>
                ))}
              </div>
              <Link to="/profile" className="btn-secondary mt-4 w-full">
                Edit Skills
              </Link>
            </div>
          </aside>
        ) : null}
      </div>
    </div>
  );
}
