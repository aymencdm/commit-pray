import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { errorMessage } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import Avatar from "../components/Avatar";
import { useToast } from "../components/Toast";
import { LoadingSkeleton } from "../components/PageState";
import { PROJECT_TYPE_LABELS, formatDate } from "../lib/format";
import type { AdminUser, AdminUserDetail, SkillCategory } from "../types";

function AdminUserProjects({ userId }: { userId: string }) {
  const query = useQuery({
    queryKey: ["admin-user", userId],
    queryFn: () => api.adminGetUser(userId),
  });

  if (query.isLoading) {
    return <p className="mt-3 text-sm text-slate-500">Loading project relationships…</p>;
  }
  if (query.isError) {
    return <p className="mt-3 text-sm text-red-600">Could not load this user's projects.</p>;
  }

  const detail = query.data as AdminUserDetail;
  return (
    <div className="mt-4 grid gap-4 md:grid-cols-2">
      <section className="rounded-xl border border-slate-200 p-3">
        <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">
          Projects managed
        </h3>
        {detail.managed_projects.length === 0 ? (
          <p className="mt-2 text-sm text-slate-500">None</p>
        ) : (
          <ul className="mt-2 space-y-2">
            {detail.managed_projects.map((project) => (
              <li key={project.id} className="rounded-lg bg-slate-50 p-2 text-sm">
                <p className="font-semibold text-slate-900">{project.title}</p>
                <p className="text-xs text-slate-500">
                  {PROJECT_TYPE_LABELS[project.type]} · {project.status} · {project.member_count}{" "}
                  members
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="rounded-xl border border-slate-200 p-3">
        <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">
          Projects involved in
        </h3>
        {detail.involved_projects.length === 0 ? (
          <p className="mt-2 text-sm text-slate-500">None</p>
        ) : (
          <ul className="mt-2 space-y-2">
            {detail.involved_projects.map((project) => (
              <li key={project.id} className="rounded-lg bg-slate-50 p-2 text-sm">
                <p className="font-semibold text-slate-900">{project.title}</p>
                <p className="text-xs text-slate-500">
                  {project.role} · {PROJECT_TYPE_LABELS[project.type]} · {project.status}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="rounded-xl border border-slate-200 p-3 md:col-span-2">
        <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">Skills</h3>
        <div className="mt-2 flex flex-wrap gap-1.5">
          {detail.skills.length === 0 ? (
            <span className="text-sm text-slate-500">No explicit skills</span>
          ) : (
            detail.skills.map((skill) => (
              <span
                key={skill.id}
                className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs text-slate-600"
              >
                {skill.name}
              </span>
            ))
          )}
        </div>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {detail.skill_categories.map((category) => (
            <span
              key={category.id}
              className="rounded-full border border-brand-200 bg-brand-50 px-2 py-0.5 text-xs font-medium text-brand-700"
            >
              {category.name}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}

function CategoryCard({ category }: { category: SkillCategory }) {
  const queryClient = useQueryClient();
  const toast = useToast();
  const [name, setName] = useState(category.name);
  const [skillName, setSkillName] = useState("");
  const [editing, setEditing] = useState(false);

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: ["skill-categories"] });
    void queryClient.invalidateQueries({ queryKey: ["skills"] });
  };

  const renameMutation = useMutation({
    mutationFn: () => api.adminUpdateCategory(category.id, name.trim()),
    onSuccess: () => {
      setEditing(false);
      invalidate();
      toast.push("Category renamed.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const deleteMutation = useMutation({
    mutationFn: () => api.adminDeleteCategory(category.id),
    onSuccess: () => {
      invalidate();
      toast.push("Category deleted.", "info");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const addSkillMutation = useMutation({
    mutationFn: () => api.adminCreateSkill(skillName.trim(), category.id),
    onSuccess: () => {
      setSkillName("");
      invalidate();
      toast.push("Subskill added.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const deleteSkillMutation = useMutation({
    mutationFn: (skillId: number) => api.adminDeleteSkill(skillId),
    onSuccess: () => {
      invalidate();
      toast.push("Subskill deleted.", "info");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  return (
    <article className="card p-4">
      <div className="flex items-start justify-between gap-2">
        {editing ? (
          <div className="flex flex-1 gap-2">
            <input
              className="input"
              value={name}
              onChange={(event) => setName(event.target.value)}
              maxLength={60}
            />
            <button
              type="button"
              className="btn-primary"
              onClick={() => renameMutation.mutate()}
              disabled={!name.trim() || renameMutation.isPending}
            >
              Save
            </button>
            <button type="button" className="btn-secondary" onClick={() => setEditing(false)}>
              Cancel
            </button>
          </div>
        ) : (
          <>
            <h3 className="text-base font-bold text-slate-900">{category.name}</h3>
            <div className="flex gap-2">
              <button type="button" className="text-xs font-semibold text-brand-700" onClick={() => setEditing(true)}>
                Rename
              </button>
              <button
                type="button"
                className="text-xs font-semibold text-red-600"
                onClick={() => {
                  if (window.confirm(`Delete the category "${category.name}"?`)) {
                    deleteMutation.mutate();
                  }
                }}
              >
                Delete
              </button>
            </div>
          </>
        )}
      </div>

      <div className="mt-3 flex flex-wrap gap-1.5">
        {category.skills.length === 0 ? (
          <span className="text-sm text-slate-500">No subskills yet.</span>
        ) : (
          category.skills.map((skill) => (
            <span
              key={skill.id}
              className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs text-slate-700"
            >
              {skill.name}
              <button
                type="button"
                className="text-red-500"
                aria-label={`Delete ${skill.name}`}
                onClick={() => deleteSkillMutation.mutate(skill.id)}
              >
                ×
              </button>
            </span>
          ))
        )}
      </div>

      <form
        className="mt-3 flex gap-2"
        onSubmit={(event) => {
          event.preventDefault();
          if (skillName.trim()) addSkillMutation.mutate();
        }}
      >
        <label className="sr-only" htmlFor={`skill-${category.id}`}>
          New subskill for {category.name}
        </label>
        <input
          id={`skill-${category.id}`}
          className="input"
          value={skillName}
          onChange={(event) => setSkillName(event.target.value)}
          placeholder="Add subskill…"
          maxLength={40}
        />
        <button
          type="submit"
          className="btn-secondary shrink-0"
          disabled={!skillName.trim() || addSkillMutation.isPending}
        >
          Add
        </button>
      </form>
    </article>
  );
}

export default function Admin() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const toast = useToast();
  const [tab, setTab] = useState<"users" | "skills">("users");
  const [search, setSearch] = useState("");
  const [includeArchived, setIncludeArchived] = useState(false);
  const [expandedUser, setExpandedUser] = useState<string | null>(null);
  const [showCreateAdmin, setShowCreateAdmin] = useState(false);
  const [newCategory, setNewCategory] = useState("");

  const [adminForm, setAdminForm] = useState({
    email: "",
    username: "",
    name: "",
    password: "",
    major: "",
  });

  const usersQuery = useQuery({
    queryKey: ["admin-users", search, includeArchived],
    queryFn: () =>
      api.adminListUsers({ q: search.trim() || undefined, includeArchived }),
    enabled: tab === "users",
  });

  const categoriesQuery = useQuery({
    queryKey: ["skill-categories"],
    queryFn: () => api.listSkillCategories(),
    enabled: tab === "skills",
  });

  function invalidateUsers() {
    void queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    void queryClient.invalidateQueries({ queryKey: ["admin-user"] });
  }

  const archiveMutation = useMutation({
    mutationFn: (id: string) => api.adminArchiveUser(id),
    onSuccess: () => {
      invalidateUsers();
      toast.push("User archived.", "info");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const restoreMutation = useMutation({
    mutationFn: (id: string) => api.adminRestoreUser(id),
    onSuccess: () => {
      invalidateUsers();
      toast.push("User restored.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.adminDeleteUser(id),
    onSuccess: () => {
      invalidateUsers();
      toast.push("User deleted.", "info");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const createAdminMutation = useMutation({
    mutationFn: () =>
      api.adminCreateAdmin({
        email: adminForm.email.trim(),
        username: adminForm.username.trim().toLowerCase(),
        name: adminForm.name.trim(),
        password: adminForm.password,
        major: adminForm.major.trim() || null,
      }),
    onSuccess: () => {
      setAdminForm({ email: "", username: "", name: "", password: "", major: "" });
      setShowCreateAdmin(false);
      invalidateUsers();
      toast.push("Admin account created.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  const createCategoryMutation = useMutation({
    mutationFn: () => api.adminCreateCategory(newCategory.trim()),
    onSuccess: () => {
      setNewCategory("");
      void queryClient.invalidateQueries({ queryKey: ["skill-categories"] });
      void queryClient.invalidateQueries({ queryKey: ["skills"] });
      toast.push("Category created.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  function submitAdminForm(event: FormEvent) {
    event.preventDefault();
    createAdminMutation.mutate();
  }

  const users = (usersQuery.data ?? []) as AdminUser[];
  const categories = (categoriesQuery.data ?? []) as SkillCategory[];

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Admin Panel</h1>
          <p className="mt-1 text-sm text-slate-600">
            Manage users, admin accounts, and the skill taxonomy.
          </p>
        </div>
        <span className="rounded-full border border-brand-200 bg-brand-50 px-3 py-1 text-xs font-semibold text-brand-700">
          Signed in as @{user?.username}
        </span>
      </div>

      <div className="mt-6 flex gap-2 border-b border-slate-200">
        {(["users", "skills"] as const).map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => setTab(item)}
            className={`px-4 py-2 text-sm font-semibold ${
              tab === item
                ? "border-b-2 border-brand-600 text-brand-700"
                : "text-slate-500 hover:text-slate-800"
            }`}
          >
            {item === "users" ? "Users" : "Skill taxonomy"}
          </button>
        ))}
      </div>

      {tab === "users" ? (
        <section className="mt-6">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex-1">
              <label className="sr-only" htmlFor="admin-user-search">
                Search users
              </label>
              <input
                id="admin-user-search"
                className="input"
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search username, name, or email…"
              />
            </div>
            <label className="flex items-center gap-2 text-sm text-slate-700">
              <input
                type="checkbox"
                className="h-4 w-4 rounded border-slate-300 text-brand-600"
                checked={includeArchived}
                onChange={(event) => setIncludeArchived(event.target.checked)}
              />
              Show archived
            </label>
            <button
              type="button"
              className="btn-primary"
              onClick={() => setShowCreateAdmin((current) => !current)}
            >
              + Create admin
            </button>
          </div>

          {showCreateAdmin ? (
            <form className="card mt-4 space-y-3 p-5" onSubmit={submitAdminForm}>
              <h2 className="text-lg font-semibold text-slate-900">Create an admin account</h2>
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <label className="label" htmlFor="admin-username">
                    Username
                  </label>
                  <input
                    id="admin-username"
                    className="input"
                    value={adminForm.username}
                    onChange={(event) =>
                      setAdminForm({ ...adminForm, username: event.target.value })
                    }
                    minLength={3}
                    maxLength={30}
                    required
                  />
                </div>
                <div>
                  <label className="label" htmlFor="admin-name">
                    Full name
                  </label>
                  <input
                    id="admin-name"
                    className="input"
                    value={adminForm.name}
                    onChange={(event) => setAdminForm({ ...adminForm, name: event.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="label" htmlFor="admin-email">
                    Email
                  </label>
                  <input
                    id="admin-email"
                    className="input"
                    type="email"
                    value={adminForm.email}
                    onChange={(event) => setAdminForm({ ...adminForm, email: event.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="label" htmlFor="admin-major">
                    Major <span className="font-normal text-slate-400">(optional)</span>
                  </label>
                  <input
                    id="admin-major"
                    className="input"
                    value={adminForm.major}
                    onChange={(event) => setAdminForm({ ...adminForm, major: event.target.value })}
                  />
                </div>
                <div>
                  <label className="label" htmlFor="admin-password">
                    Password
                  </label>
                  <input
                    id="admin-password"
                    className="input"
                    type="password"
                    value={adminForm.password}
                    onChange={(event) =>
                      setAdminForm({ ...adminForm, password: event.target.value })
                    }
                    minLength={8}
                    required
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2">
                <button type="button" className="btn-secondary" onClick={() => setShowCreateAdmin(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary" disabled={createAdminMutation.isPending}>
                  {createAdminMutation.isPending ? "Creating…" : "Create admin"}
                </button>
              </div>
            </form>
          ) : null}

          <div className="mt-4 space-y-3">
            {usersQuery.isLoading ? <LoadingSkeleton rows={3} /> : null}
            {usersQuery.isError ? (
              <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                Could not load users.
              </p>
            ) : null}
            {users.map((account) => {
              const isSelf = account.id === user?.id;
              return (
                <article key={account.id} className="card p-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="flex items-start gap-3">
                      <Avatar name={account.name} />
                      <div>
                        <p className="text-sm font-bold text-slate-900">
                          @{account.username}
                          {account.role === "admin" ? (
                            <span className="ml-2 rounded-full border border-brand-200 bg-brand-50 px-2 py-0.5 text-[10px] font-bold uppercase text-brand-700">
                              Admin
                            </span>
                          ) : null}
                          {account.is_archived ? (
                            <span className="ml-2 rounded-full border border-amber-200 bg-amber-50 px-2 py-0.5 text-[10px] font-bold uppercase text-amber-700">
                              Archived
                            </span>
                          ) : null}
                        </p>
                        <p className="text-xs text-slate-500">
                          {account.name} · {account.email}
                        </p>
                        <p className="mt-1 text-xs text-slate-500">
                          {account.managed_project_count} managed ·{" "}
                          {account.involved_project_count} involved · joined{" "}
                          {formatDate(account.created_at)}
                        </p>
                      </div>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <button
                        type="button"
                        className="btn-secondary"
                        onClick={() =>
                          setExpandedUser((current) =>
                            current === account.id ? null : account.id,
                          )
                        }
                        aria-expanded={expandedUser === account.id}
                      >
                        {expandedUser === account.id ? "Hide projects" : "View projects"}
                      </button>
                      {account.is_archived ? (
                        <button
                          type="button"
                          className="btn-secondary"
                          disabled={restoreMutation.isPending}
                          onClick={() => restoreMutation.mutate(account.id)}
                        >
                          Restore
                        </button>
                      ) : (
                        <button
                          type="button"
                          className="btn-secondary"
                          disabled={isSelf || archiveMutation.isPending}
                          title={isSelf ? "You cannot archive your own account" : undefined}
                          onClick={() => archiveMutation.mutate(account.id)}
                        >
                          Archive
                        </button>
                      )}
                      <button
                        type="button"
                        className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm font-semibold text-red-700 disabled:cursor-not-allowed disabled:opacity-50"
                        disabled={isSelf || deleteMutation.isPending}
                        title={isSelf ? "You cannot delete your own account" : undefined}
                        onClick={() => {
                          if (
                            window.confirm(
                              `Delete @${account.username}? This also deletes projects they own and cannot be undone.`,
                            )
                          ) {
                            deleteMutation.mutate(account.id);
                          }
                        }}
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                  {expandedUser === account.id ? (
                    <AdminUserProjects userId={account.id} />
                  ) : null}
                </article>
              );
            })}
          </div>
        </section>
      ) : (
        <section className="mt-6">
          <form
            className="flex flex-wrap items-end gap-3"
            onSubmit={(event) => {
              event.preventDefault();
              if (newCategory.trim()) createCategoryMutation.mutate();
            }}
          >
            <div className="flex-1">
              <label className="label" htmlFor="new-category">
                New skill category
              </label>
              <input
                id="new-category"
                className="input"
                value={newCategory}
                onChange={(event) => setNewCategory(event.target.value)}
                maxLength={60}
                placeholder="e.g. Cloud & DevOps"
              />
            </div>
            <button
              type="submit"
              className="btn-primary"
              disabled={!newCategory.trim() || createCategoryMutation.isPending}
            >
              Add category
            </button>
          </form>

          <div className="mt-5 grid gap-4 md:grid-cols-2">
            {categoriesQuery.isLoading ? <LoadingSkeleton rows={3} /> : null}
            {categories.map((category) => (
              <CategoryCard key={category.id} category={category} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
