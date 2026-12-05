import { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { errorMessage } from "../api/client";
import { useToast } from "../components/Toast";
import StatusBadge from "../components/StatusBadge";
import { EmptyState, ErrorState, LoadingSkeleton } from "../components/PageState";
import { formatDate, scoreClasses } from "../lib/format";
import type { IncomingApplication } from "../types";

function ProjectApplicants({
  projectId,
  onAccept,
  onDecline,
  busyId,
}: {
  projectId: number;
  onAccept: (id: number) => void;
  onDecline: (id: number) => void;
  busyId: number | null;
}) {
  const query = useQuery({
    queryKey: ["project-applications", projectId],
    queryFn: () => api.projectApplications(projectId),
  });

  if (query.isLoading) {
    return <p className="mt-4 text-sm text-slate-500">Loading applicants…</p>;
  }
  if (query.isError) {
    return <p className="mt-4 text-sm text-red-600">Could not load applicants.</p>;
  }

  const applications = query.data ?? [];
  if (applications.length === 0) {
    return <p className="mt-4 text-sm text-slate-500">No applications yet.</p>;
  }

  return (
    <ul className="mt-4 space-y-3">
      {applications.map((application: IncomingApplication) => (
        <li key={application.id} className="rounded-xl border border-slate-200 p-4">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <p className="text-sm font-bold text-slate-900">{application.applicant.name}</p>
              <p className="text-xs text-slate-500">
                {application.role_title} · applied {formatDate(application.created_at)}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className={`rounded-full border px-2 py-0.5 text-xs font-semibold ${scoreClasses(application.score)}`}>
                {application.score} match
              </span>
              <StatusBadge status={application.status} />
            </div>
          </div>

          <p className="mt-2 text-sm text-slate-700">{application.pitch}</p>
          {application.link ? (
            <a
              href={application.link}
              target="_blank"
              rel="noreferrer noopener"
              className="mt-1 inline-block text-xs font-semibold text-brand-700 hover:underline"
            >
              View link
            </a>
          ) : null}
          <p className="mt-2 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-600">
            {application.breakdown.explanation}
          </p>

          {application.status === "pending" ? (
            <div className="mt-3 flex gap-2">
              <button
                type="button"
                className="btn-primary"
                disabled={busyId === application.id}
                onClick={() => onAccept(application.id)}
              >
                Accept
              </button>
              <button
                type="button"
                className="btn-secondary"
                disabled={busyId === application.id}
                onClick={() => onDecline(application.id)}
              >
                Decline
              </button>
            </div>
          ) : null}
        </li>
      ))}
    </ul>
  );
}

export default function MyProjects() {
  const queryClient = useQueryClient();
  const toast = useToast();
  const [expandedProject, setExpandedProject] = useState<number | null>(null);

  const projectsQuery = useQuery({
    queryKey: ["my-projects"],
    queryFn: () => api.myProjects(),
  });
  const applicationsQuery = useQuery({
    queryKey: ["my-applications"],
    queryFn: () => api.myApplications(),
  });

  function invalidateEverything() {
    void queryClient.invalidateQueries({ queryKey: ["my-projects"] });
    void queryClient.invalidateQueries({ queryKey: ["my-applications"] });
    void queryClient.invalidateQueries({ queryKey: ["project-applications"] });
    void queryClient.invalidateQueries({ queryKey: ["projects"] });
    void queryClient.invalidateQueries({ queryKey: ["recommended"] });
  }

  const acceptMutation = useMutation({
    mutationFn: (id: number) => api.accept(id),
    onSuccess: () => {
      invalidateEverything();
      toast.push("Applicant accepted.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const declineMutation = useMutation({
    mutationFn: (id: number) => api.decline(id),
    onSuccess: () => {
      invalidateEverything();
      toast.push("Applicant declined.", "info");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const withdrawMutation = useMutation({
    mutationFn: (id: number) => api.withdraw(id),
    onSuccess: () => {
      invalidateEverything();
      toast.push("Application withdrawn.", "info");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const busyId =
    (acceptMutation.isPending ? acceptMutation.variables : null) ??
    (declineMutation.isPending ? declineMutation.variables : null) ??
    null;

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            My Projects &amp; Applications
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Review incoming applicants and track the roles you applied to.
          </p>
        </div>
        <Link to="/projects/new" className="btn-primary">
          + Post Project
        </Link>
      </div>

      <section className="mt-8">
        <h2 className="text-lg font-bold text-slate-900">Projects I Lead</h2>
        <div className="mt-3 space-y-3">
          {projectsQuery.isLoading ? <LoadingSkeleton rows={2} /> : null}
          {projectsQuery.isError ? (
            <ErrorState
              message="Could not load your projects."
              onRetry={() => void projectsQuery.refetch()}
            />
          ) : null}
          {projectsQuery.data && projectsQuery.data.length === 0 ? (
            <EmptyState
              title="You have not posted a project yet"
              description="Post a project with the roles your team still needs."
              action={
                <Link to="/projects/new" className="btn-primary">
                  Post your first project
                </Link>
              }
            />
          ) : null}
          {(projectsQuery.data ?? []).map((project) => (
            <article key={project.id} className="card p-5">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <h3 className="text-lg font-bold text-slate-900">
                    <Link to={`/projects/${project.id}`} className="hover:text-brand-700">
                      {project.title}
                    </Link>
                  </h3>
                  <p className="text-xs text-slate-500">
                    {project.open_role_count} open role
                    {project.open_role_count === 1 ? "" : "s"} · team {project.member_count}/
                    {project.max_members}
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <StatusBadge status={project.status} />
                  <Link to={`/projects/${project.id}/edit`} className="btn-secondary">
                    Edit
                  </Link>
                  <button
                    type="button"
                    className="btn-secondary"
                    onClick={() =>
                      setExpandedProject((current) => (current === project.id ? null : project.id))
                    }
                    aria-expanded={expandedProject === project.id}
                  >
                    {expandedProject === project.id ? "Hide applicants" : "Review applicants"}
                  </button>
                </div>
              </div>

              {expandedProject === project.id ? (
                <ProjectApplicants
                  projectId={project.id}
                  onAccept={(id) => acceptMutation.mutate(id)}
                  onDecline={(id) => declineMutation.mutate(id)}
                  busyId={busyId}
                />
              ) : null}
            </article>
          ))}
        </div>
      </section>

      <section className="mt-10">
        <h2 className="text-lg font-bold text-slate-900">My Applications</h2>
        <div className="mt-3 space-y-3">
          {applicationsQuery.isLoading ? <LoadingSkeleton rows={2} /> : null}
          {applicationsQuery.isError ? (
            <ErrorState
              message="Could not load your applications."
              onRetry={() => void applicationsQuery.refetch()}
            />
          ) : null}
          {applicationsQuery.data && applicationsQuery.data.length === 0 ? (
            <EmptyState
              title="No applications yet"
              description="Browse projects and apply to a role that fits your skills."
              action={
                <Link to="/projects" className="btn-primary">
                  Browse projects
                </Link>
              }
            />
          ) : null}
          {(applicationsQuery.data ?? []).map((application) => (
            <article
              key={application.id}
              className="card flex flex-wrap items-center justify-between gap-3 p-4"
            >
              <div className="min-w-0">
                <h3 className="text-sm font-bold text-slate-900">
                  <Link to={`/projects/${application.project_id}`} className="hover:text-brand-700">
                    {application.project_title}
                  </Link>
                </h3>
                <p className="text-xs text-slate-500">
                  {application.role_title} · applied {formatDate(application.created_at)}
                </p>
                <p className="mt-1 line-clamp-2 text-xs text-slate-600">
                  {application.breakdown.explanation}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className={`rounded-full border px-2 py-0.5 text-xs font-semibold ${scoreClasses(application.score)}`}>
                  {application.score}
                </span>
                <StatusBadge status={application.status} />
                {application.status === "pending" ? (
                  <button
                    type="button"
                    className="btn-secondary"
                    disabled={withdrawMutation.isPending && withdrawMutation.variables === application.id}
                    onClick={() => withdrawMutation.mutate(application.id)}
                  >
                    Withdraw
                  </button>
                ) : null}
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
