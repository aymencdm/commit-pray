import { useEffect, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { errorMessage } from "../api/client";
import { useToast } from "../components/Toast";
import MatchBreakdownPanel from "../components/MatchBreakdownPanel";
import StatusBadge from "../components/StatusBadge";
import { ErrorState, LoadingSkeleton } from "../components/PageState";
import {
  APPLICATION_STATUS_LABELS,
  PROJECT_TYPE_LABELS,
  categoryLabel,
  formatDate,
  scoreClasses,
} from "../lib/format";
import type { Application } from "../types";

export default function ProjectDetail() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const toast = useToast();

  const [selectedRoleId, setSelectedRoleId] = useState<number | null>(null);
  const [pitch, setPitch] = useState("");
  const [link, setLink] = useState("");
  const [result, setResult] = useState<Application | null>(null);
  const [formError, setFormError] = useState<string | null>(null);

  const projectQuery = useQuery({
    queryKey: ["project", id],
    queryFn: () => api.getProject(id as string),
    enabled: Boolean(id),
  });

  const project = projectQuery.data;

  useEffect(() => {
    setSelectedRoleId(null);
    setPitch("");
    setLink("");
    setResult(null);
    setFormError(null);
  }, [id]);

  useEffect(() => {
    if (!project || selectedRoleId !== null) return;
    const open = project.role_slots.filter((slot) => slot.status === "open");
    const candidate = open.find((slot) => !slot.my_application_status) ?? open[0];
    if (candidate) {
      setSelectedRoleId(candidate.id);
    }
  }, [project, selectedRoleId]);

  const selectedRole = project?.role_slots.find((slot) => slot.id === selectedRoleId);

  const applyMutation = useMutation({
    mutationFn: (variables: { roleId: number; pitch: string; link: string | null }) =>
      api.apply(variables.roleId, { pitch: variables.pitch, link: variables.link }),
    onSuccess: (application) => {
      setResult(application);
      setFormError(null);
      toast.push("Application submitted.", "success");
      void queryClient.invalidateQueries({ queryKey: ["project", id] });
      void queryClient.invalidateQueries({ queryKey: ["my-applications"] });
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
      void queryClient.invalidateQueries({ queryKey: ["recommended"] });
    },
    onError: (error) => {
      const message = errorMessage(error);
      setFormError(message);
      toast.push(message, "error");
    },
  });

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setFormError(null);
    if (!selectedRole) {
      setFormError("Choose a role first.");
      return;
    }
    const trimmed = pitch.trim();
    if (trimmed.length < 10) {
      setFormError("Pitch must be at least 10 characters.");
      return;
    }
    if (trimmed.length > 500) {
      setFormError("Pitch must be at most 500 characters.");
      return;
    }
    applyMutation.mutate({ roleId: selectedRole.id, pitch: trimmed, link: link.trim() || null });
  }

  if (projectQuery.isLoading) {
    return (
      <div className="mx-auto max-w-6xl px-4 py-10">
        <LoadingSkeleton rows={3} />
      </div>
    );
  }

  if (projectQuery.isError || !project) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10">
        <ErrorState
          message="Could not load this project."
          onRetry={() => void projectQuery.refetch()}
        />
      </div>
    );
  }

  const openSlots = project.role_slots.filter((slot) => slot.status === "open");
  const alreadyApplied = selectedRole?.my_application_status ?? null;
  const canApply =
    project.status === "active" &&
    Boolean(selectedRole) &&
    selectedRole?.status === "open" &&
    !alreadyApplied;

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <Link to="/projects" className="text-sm font-semibold text-brand-700 hover:underline">
        ← Back to browse
      </Link>

      <div className="mt-4 grid gap-6 lg:grid-cols-[1fr_380px]">
        <div className="space-y-6">
          <section className="card p-6">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-brand-600">
                  {PROJECT_TYPE_LABELS[project.type]} · posted {formatDate(project.created_at)}
                </p>
                <h1 className="mt-1 text-3xl font-black tracking-tight text-slate-900">
                  {project.title}
                </h1>
              </div>
              <StatusBadge status={project.status} />
            </div>

            <p className="mt-4 whitespace-pre-line text-sm leading-relaxed text-slate-700">
              {project.description}
            </p>

            <div className="mt-5 flex flex-wrap gap-4 border-t border-slate-100 pt-4 text-sm text-slate-600">
              <span>
                Team <strong className="text-slate-900">{project.member_count}/{project.max_members}</strong>
              </span>
              <span>
                <strong className="text-slate-900">{openSlots.length}</strong> open role
                {openSlots.length === 1 ? "" : "s"}
              </span>
              <span>
                Led by <strong className="text-slate-900">{project.owner.name}</strong>
              </span>
            </div>
          </section>

          <section className="card p-6">
            <h2 className="text-lg font-semibold text-slate-900">Current team</h2>
            <ul className="mt-3 divide-y divide-slate-100">
              {project.members.map((member) => (
                <li key={member.user_id} className="flex items-center justify-between gap-3 py-2">
                  <div>
                    <p className="text-sm font-medium text-slate-900">{member.name}</p>
                    <p className="text-xs text-slate-500">{member.major || "Student"}</p>
                  </div>
                  <span className="text-xs font-medium text-slate-500">
                    {member.role_title ?? "Project lead"}
                  </span>
                </li>
              ))}
            </ul>
          </section>

          <section
            className="rounded-2xl border border-amber-200 bg-amber-50 p-5"
            aria-label="Team gap analysis"
          >
            <h2 className="text-lg font-semibold text-amber-900">Team still needs</h2>
            {project.missing_categories.length > 0 ? (
              <p className="mt-2 text-sm text-amber-900">
                {project.missing_categories.map((category) => categoryLabel(category)).join(", ")}
              </p>
            ) : (
              <p className="mt-2 text-sm text-amber-900">
                Every open role category is already covered by a member's skills.
              </p>
            )}
            {project.missing_skills.length > 0 ? (
              <div className="mt-3">
                <p className="text-xs font-semibold uppercase tracking-wide text-amber-800">
                  Missing skills
                </p>
                <div className="mt-1 flex flex-wrap gap-1.5">
                  {project.missing_skills.map((skill) => (
                    <span
                      key={skill}
                      className="rounded-full border border-amber-300 bg-white px-2 py-0.5 text-xs font-medium text-amber-800"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            ) : null}
          </section>

          <section className="card p-6">
            <h2 className="text-lg font-semibold text-slate-900">Role slots</h2>
            <ul className="mt-3 space-y-3">
              {project.role_slots.map((slot) => (
                <li key={slot.id} className="rounded-xl border border-slate-200 p-4">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{slot.title}</h3>
                      <p className="text-xs text-slate-500">
                        {categoryLabel(slot.category)} · {slot.hrs_per_week}h/wk
                      </p>
                    </div>
                    <StatusBadge status={slot.status} />
                  </div>
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {slot.skills.map((skill) => (
                      <span
                        key={skill.id}
                        className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs text-slate-600"
                      >
                        {skill.name}
                      </span>
                    ))}
                  </div>
                  {slot.my_match ? (
                    <p className="mt-2 text-xs text-slate-600">
                      Your match:{" "}
                      <span className={`rounded-full border px-2 py-0.5 font-semibold ${scoreClasses(slot.my_match.score)}`}>
                        {slot.my_match.score}
                      </span>
                    </p>
                  ) : null}
                </li>
              ))}
            </ul>
          </section>
        </div>

        <aside className="space-y-4">
          {project.is_owner ? (
            <section className="card p-5">
              <h2 className="text-lg font-semibold text-slate-900">You lead this project</h2>
              <p className="mt-2 text-sm text-slate-600">
                Review applicants, accept teammates, and track the team from My Projects.
              </p>
              <div className="mt-4 flex flex-col gap-2">
                <Link to={`/projects/${project.id}/edit`} className="btn-primary w-full">
                  Edit project
                </Link>
                <Link to="/my" className="btn-secondary w-full">
                  Review applicants
                </Link>
              </div>
            </section>
          ) : project.status === "closed" ? (
            <section className="card p-5">
              <h2 className="text-lg font-semibold text-slate-900">This project is closed</h2>
              <p className="mt-2 text-sm text-slate-600">
                The lead is no longer recruiting for this project.
              </p>
            </section>
          ) : openSlots.length === 0 ? (
            <section className="card p-5">
              <h2 className="text-lg font-semibold text-slate-900">All roles are filled</h2>
              <p className="mt-2 text-sm text-slate-600">
                This project is not accepting new applications right now.
              </p>
            </section>
          ) : (
            <section className="card p-5" aria-labelledby="quick-apply-title">
              <h2 id="quick-apply-title" className="text-lg font-semibold text-slate-900">
                Quick Role Apply
              </h2>

              <form className="mt-4 space-y-4" onSubmit={handleSubmit}>
                <div>
                  <label className="label" htmlFor="role-select">
                    Role
                  </label>
                  <select
                    id="role-select"
                    className="input"
                    value={selectedRoleId ?? ""}
                    onChange={(event) => {
                      const value = Number(event.target.value);
                      setSelectedRoleId(Number.isFinite(value) && value > 0 ? value : null);
                      setResult(null);
                      setFormError(null);
                    }}
                  >
                    {openSlots.map((slot) => (
                      <option key={slot.id} value={slot.id}>
                        {slot.title}
                        {slot.my_application_status
                          ? ` (${APPLICATION_STATUS_LABELS[slot.my_application_status]})`
                          : ""}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="label" htmlFor="pitch">
                    Your pitch
                  </label>
                  <textarea
                    id="pitch"
                    className="input min-h-28"
                    value={pitch}
                    onChange={(event) => setPitch(event.target.value)}
                    maxLength={500}
                    placeholder="Why are you a good fit for this role?"
                    required
                  />
                  <p className="mt-1 text-right text-xs text-slate-500">{pitch.length}/500</p>
                </div>

                <div>
                  <label className="label" htmlFor="application-link">
                    Link <span className="font-normal text-slate-400">(optional)</span>
                  </label>
                  <input
                    id="application-link"
                    className="input"
                    type="url"
                    value={link}
                    onChange={(event) => setLink(event.target.value)}
                    placeholder="https://github.com/you"
                  />
                </div>

                {alreadyApplied ? (
                  <p className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800">
                    You already applied to this role ({APPLICATION_STATUS_LABELS[alreadyApplied]}).
                  </p>
                ) : null}

                {formError ? (
                  <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700" role="alert">
                    {formError}
                  </p>
                ) : null}

                <button
                  type="submit"
                  className="btn-primary w-full"
                  disabled={!canApply || applyMutation.isPending}
                >
                  {applyMutation.isPending ? "Submitting…" : "Submit application"}
                </button>
              </form>
            </section>
          )}

          {result ? (
            <div aria-live="polite">
              <MatchBreakdownPanel match={result.breakdown} title={`Your match · ${result.role_title}`} />
            </div>
          ) : null}

          {selectedRole?.my_match && !result ? (
            <MatchBreakdownPanel match={selectedRole.my_match} title={`Your match · ${selectedRole.title}`} />
          ) : null}
        </aside>
      </div>
    </div>
  );
}
