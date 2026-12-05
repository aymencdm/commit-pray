import { EmptyState } from "../components/PageState";

export default function NewProject() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold tracking-tight text-slate-900">Post a Project</h1>
      <p className="mt-1 text-sm text-slate-600">
        Dynamic role-slot rows arrive in Phase 4.
      </p>
      <div className="mt-6">
        <EmptyState
          title="Project form not connected yet"
          description="This screen will let project leads describe the project and add role slots."
        />
      </div>
    </div>
  );
}
