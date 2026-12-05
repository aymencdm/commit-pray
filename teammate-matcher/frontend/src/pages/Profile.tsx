import { EmptyState } from "../components/PageState";

export default function Profile() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold tracking-tight text-slate-900">My Profile</h1>
      <p className="mt-1 text-sm text-slate-600">
        Profile editing, skills, and motivations arrive in Phase 4.
      </p>
      <div className="mt-6">
        <EmptyState
          title="Profile form not connected yet"
          description="This screen will let students set skills, availability, weekly hours, and motivations."
        />
      </div>
    </div>
  );
}
