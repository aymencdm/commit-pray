import { EmptyState } from "../components/PageState";

export default function MyProjects() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <h1 className="text-2xl font-bold tracking-tight text-slate-900">My Projects &amp; Applications</h1>
      <p className="mt-1 text-sm text-slate-600">
        Incoming applicants and your applications arrive in Phase 4.
      </p>
      <div className="mt-6">
        <EmptyState
          title="Nothing to show yet"
          description="Once projects and applications are wired up, this page will list both sides of the process."
        />
      </div>
    </div>
  );
}
