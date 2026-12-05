import { useEffect, useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { errorMessage } from "../api/client";
import SkillSelector from "../components/SkillSelector";
import { useToast } from "../components/Toast";
import { ErrorState, LoadingSkeleton } from "../components/PageState";
import {
  PROJECT_TYPES,
  PROJECT_TYPE_LABELS,
  ROLE_CATEGORIES,
  categoryLabel,
} from "../lib/format";
import type { ProjectType, RoleCategory, RoleSlot } from "../types";

function RoleSlotEditor({
  slot,
  projectId,
  categories,
  allSkills,
}: {
  slot: RoleSlot;
  projectId: string;
  categories: { id: number; name: string; skills: { id: number; name: string; category_id: number; is_custom: boolean }[] }[];
  allSkills: { id: number; name: string; category_id: number; is_custom: boolean }[];
}) {
  const queryClient = useQueryClient();
  const toast = useToast();
  const [title, setTitle] = useState(slot.title);
  const [category, setCategory] = useState<RoleCategory>(slot.category);
  const [hours, setHours] = useState(slot.hrs_per_week);
  const [skillIds, setSkillIds] = useState<number[]>(slot.skills.map((skill) => skill.id));
  const [slotStatus, setSlotStatus] = useState<"open" | "closed">(
    slot.status === "closed" ? "closed" : "open",
  );

  const mutation = useMutation({
    mutationFn: () =>
      api.updateRole(slot.id, {
        title: title.trim(),
        category,
        hrs_per_week: hours,
        skill_ids: skillIds,
        ...(slot.status !== "filled" ? { status: slotStatus } : {}),
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["project", projectId] });
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
      void queryClient.invalidateQueries({ queryKey: ["my-projects"] });
      toast.push("Role slot saved.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  return (
    <form
      className="rounded-xl border border-slate-200 p-4"
      onSubmit={(event) => {
        event.preventDefault();
        mutation.mutate();
      }}
    >
      <div className="flex flex-wrap items-start justify-between gap-2">
        <h3 className="text-sm font-bold text-slate-900">{slot.title}</h3>
        <span className="text-xs text-slate-500">
          {slot.status === "filled" ? "Filled slot" : `Status: ${slotStatus}`}
        </span>
      </div>

      <div className="mt-3 grid gap-3 sm:grid-cols-2">
        <div>
          <label className="label" htmlFor={`role-title-${slot.id}`}>
            Title
          </label>
          <input
            id={`role-title-${slot.id}`}
            className="input"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            maxLength={100}
            required
          />
        </div>
        <div>
          <label className="label" htmlFor={`role-category-${slot.id}`}>
            Category
          </label>
          <select
            id={`role-category-${slot.id}`}
            className="input"
            value={category}
            onChange={(event) => setCategory(event.target.value as RoleCategory)}
          >
            {ROLE_CATEGORIES.map((option) => (
              <option key={option} value={option}>
                {categoryLabel(option)}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label" htmlFor={`role-hours-${slot.id}`}>
            Hours / week
          </label>
          <input
            id={`role-hours-${slot.id}`}
            className="input"
            type="number"
            min={1}
            max={40}
            value={hours}
            onChange={(event) => setHours(Number(event.target.value))}
          />
        </div>
        <div>
          <label className="label" htmlFor={`role-status-${slot.id}`}>
            Status
          </label>
          <select
            id={`role-status-${slot.id}`}
            className="input"
            value={slot.status === "filled" ? "filled" : slotStatus}
            disabled={slot.status === "filled"}
            onChange={(event) => setSlotStatus(event.target.value as "open" | "closed")}
          >
            {slot.status === "filled" ? <option value="filled">Filled</option> : null}
            <option value="open">Open</option>
            <option value="closed">Closed</option>
          </select>
        </div>
      </div>

      <div className="mt-3">
        <SkillSelector
          label={`Required skills for ${slot.title}`}
          skills={allSkills}
          categories={categories}
          selectedIds={skillIds}
          onChange={setSkillIds}
        />
      </div>

      <div className="mt-3 flex justify-end">
        <button type="submit" className="btn-primary" disabled={mutation.isPending}>
          {mutation.isPending ? "Saving…" : "Save role slot"}
        </button>
      </div>
    </form>
  );
}

export default function EditProject() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const toast = useToast();

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [type, setType] = useState<ProjectType>("hackathon");
  const [maxMembers, setMaxMembers] = useState(4);
  const [status, setStatus] = useState<"active" | "closed">("active");
  const [formError, setFormError] = useState<string | null>(null);

  const [newRoleTitle, setNewRoleTitle] = useState("");
  const [newRoleCategory, setNewRoleCategory] = useState<RoleCategory>("backend");
  const [newRoleHours, setNewRoleHours] = useState(5);
  const [newRoleSkills, setNewRoleSkills] = useState<number[]>([]);

  const projectQuery = useQuery({
    queryKey: ["project", id],
    queryFn: () => api.getProject(id as string),
    enabled: Boolean(id),
  });
  const categoriesQuery = useQuery({
    queryKey: ["skill-categories"],
    queryFn: () => api.listSkillCategories(),
  });
  const categories = categoriesQuery.data ?? [];
  const allSkills = categories.flatMap((category) => category.skills);
  const project = projectQuery.data;

  useEffect(() => {
    if (!project) return;
    setTitle(project.title);
    setDescription(project.description);
    setType(project.type);
    setMaxMembers(project.max_members);
    setStatus(project.status === "closed" ? "closed" : "active");
  }, [project]);

  const updateMutation = useMutation({
    mutationFn: () =>
      api.updateProject(id as string, {
        title: title.trim(),
        description: description.trim(),
        type,
        max_members: maxMembers,
        status,
      }),
    onSuccess: () => {
      setFormError(null);
      void queryClient.invalidateQueries({ queryKey: ["project", id] });
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
      void queryClient.invalidateQueries({ queryKey: ["my-projects"] });
      toast.push("Project updated.", "success");
    },
    onError: (error) => {
      const message = errorMessage(error);
      setFormError(message);
      toast.push(message, "error");
    },
  });

  const addRoleMutation = useMutation({
    mutationFn: () =>
      api.addRole(id as string, {
        title: newRoleTitle.trim(),
        category: newRoleCategory,
        skill_ids: newRoleSkills,
        hrs_per_week: newRoleHours,
      }),
    onSuccess: () => {
      setNewRoleTitle("");
      setNewRoleSkills([]);
      void queryClient.invalidateQueries({ queryKey: ["project", id] });
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
      void queryClient.invalidateQueries({ queryKey: ["my-projects"] });
      toast.push("Role slot added.", "success");
    },
    onError: (error) => toast.push(errorMessage(error), "error"),
  });

  function submitBasics(event: FormEvent) {
    event.preventDefault();
    setFormError(null);
    if (!title.trim() || !description.trim()) {
      setFormError("Title and description are required.");
      return;
    }
    if (project && maxMembers < project.role_slots.length + 1) {
      setFormError("Max members must be at least the number of role slots plus the owner.");
      return;
    }
    if (project && maxMembers < project.member_count) {
      setFormError("Max members cannot be smaller than the current team.");
      return;
    }
    updateMutation.mutate();
  }

  if (projectQuery.isLoading) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10">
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

  if (!project.is_owner) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10">
        <ErrorState message="Only the project owner can edit this project." />
        <div className="mt-4 text-center">
          <Link to={`/projects/${project.id}`} className="btn-secondary">
            Back to project
          </Link>
        </div>
      </div>
    );
  }

  const canAddRole = project.role_slots.length + 2 <= maxMembers;

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link to={`/projects/${project.id}`} className="text-sm font-semibold text-brand-700 hover:underline">
            ← Back to project
          </Link>
          <h1 className="mt-2 text-2xl font-bold tracking-tight text-slate-900">Edit Project</h1>
          <p className="text-sm text-slate-600">Only the project owner can see this page.</p>
        </div>
        <button type="button" className="btn-secondary" onClick={() => navigate(`/projects/${project.id}`)}>
          View project
        </button>
      </div>

      <form className="mt-6 space-y-6" onSubmit={submitBasics}>
        <section className="card space-y-4 p-6">
          <h2 className="text-lg font-semibold text-slate-900">Project details</h2>

          <div>
            <label className="label" htmlFor="edit-project-title">
              Title
            </label>
            <input
              id="edit-project-title"
              className="input"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              maxLength={120}
              required
            />
          </div>

          <div>
            <label className="label" htmlFor="edit-project-description">
              Description
            </label>
            <textarea
              id="edit-project-description"
              className="input min-h-32"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              maxLength={5000}
              required
            />
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div>
              <label className="label" htmlFor="edit-project-type">
                Type
              </label>
              <select
                id="edit-project-type"
                className="input"
                value={type}
                onChange={(event) => setType(event.target.value as ProjectType)}
              >
                {PROJECT_TYPES.map((option) => (
                  <option key={option} value={option}>
                    {PROJECT_TYPE_LABELS[option]}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="label" htmlFor="edit-project-max">
                Max members
              </label>
              <input
                id="edit-project-max"
                className="input"
                type="number"
                min={2}
                max={12}
                value={maxMembers}
                onChange={(event) => setMaxMembers(Number(event.target.value))}
              />
            </div>
            <div>
              <label className="label" htmlFor="edit-project-status">
                Status
              </label>
              <select
                id="edit-project-status"
                className="input"
                value={status}
                onChange={(event) => setStatus(event.target.value as "active" | "closed")}
              >
                <option value="active">Active</option>
                <option value="closed">Closed</option>
              </select>
              {project.status === "full" ? (
                <p className="mt-1 text-xs text-slate-500">
                  This project is currently full. Saving status will reopen it as active.
                </p>
              ) : null}
            </div>
          </div>

          {formError ? (
            <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700" role="alert">
              {formError}
            </p>
          ) : null}

          <div className="flex justify-end">
            <button type="submit" className="btn-primary" disabled={updateMutation.isPending}>
              {updateMutation.isPending ? "Saving…" : "Save project"}
            </button>
          </div>
        </section>
      </form>

      <section className="card mt-6 space-y-4 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">Role slots</h2>
            <p className="text-sm text-slate-600">
              Edit existing roles or add a new one. Filled slots cannot change status.
            </p>
          </div>
          <span className="text-xs text-slate-500">
            Team {project.member_count}/{maxMembers} · {project.role_slots.length} roles
          </span>
        </div>

        <div className="space-y-4">
          {project.role_slots.map((slot) => (
            <RoleSlotEditor
              key={slot.id}
              slot={slot}
              projectId={project.id.toString()}
              categories={categories}
              allSkills={allSkills}
            />
          ))}
        </div>

        <form
          className="rounded-xl border border-dashed border-slate-300 p-4"
          onSubmit={(event) => {
            event.preventDefault();
            if (newRoleTitle.trim()) addRoleMutation.mutate();
          }}
        >
          <h3 className="text-sm font-bold text-slate-900">Add a role slot</h3>
          <div className="mt-3 grid gap-3 sm:grid-cols-3">
            <div>
              <label className="label" htmlFor="new-role-title">
                Title
              </label>
              <input
                id="new-role-title"
                className="input"
                value={newRoleTitle}
                onChange={(event) => setNewRoleTitle(event.target.value)}
                maxLength={100}
              />
            </div>
            <div>
              <label className="label" htmlFor="new-role-category">
                Category
              </label>
              <select
                id="new-role-category"
                className="input"
                value={newRoleCategory}
                onChange={(event) => setNewRoleCategory(event.target.value as RoleCategory)}
              >
                {ROLE_CATEGORIES.map((option) => (
                  <option key={option} value={option}>
                    {categoryLabel(option)}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="label" htmlFor="new-role-hours">
                Hours / week
              </label>
              <input
                id="new-role-hours"
                className="input"
                type="number"
                min={1}
                max={40}
                value={newRoleHours}
                onChange={(event) => setNewRoleHours(Number(event.target.value))}
              />
            </div>
          </div>
          <div className="mt-3">
            <SkillSelector
              label="Required skills for new role"
              skills={allSkills}
              categories={categories}
              selectedIds={newRoleSkills}
              onChange={setNewRoleSkills}
            />
          </div>
          <div className="mt-3 flex items-center justify-between gap-2">
            <p className="text-xs text-slate-500">
              {canAddRole
                ? "The owner plus role slots must stay within max members."
                : "Increase max members before adding another role."}
            </p>
            <button
              type="submit"
              className="btn-primary"
              disabled={!canAddRole || !newRoleTitle.trim() || addRoleMutation.isPending}
            >
              {addRoleMutation.isPending ? "Adding…" : "Add role slot"}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
