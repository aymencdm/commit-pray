import { useParams } from "react-router-dom";
import { EmptyState } from "../components/PageState";

export default function ProjectDetail() {
  const { id } = useParams<{ id: string }>();

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <h1 className="text-2xl font-bold tracking-tight text-slate-900">Project Detail</h1>
      <p className="mt-1 text-sm text-slate-600">Project ID: {id}</p>
      <div className="mt-6">
        <EmptyState
          title="Project detail arrives in Phase 4"
          description="Team, gap analysis, role slots, and Quick Role Apply will be implemented here."
        />
      </div>
    </div>
  );
}
