import { EmptyState } from "../components/PageState";

export default function Browse() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <h1 className="text-2xl font-bold tracking-tight text-slate-900">Browse Projects</h1>
      <p className="mt-1 text-sm text-slate-600">
        Filters, match scores, and the project grid arrive in Phase 4.
      </p>
      <div className="mt-6">
        <EmptyState
          title="No projects loaded yet"
          description="The browse experience will be connected to the API in Phase 4."
        />
      </div>
    </div>
  );
}
