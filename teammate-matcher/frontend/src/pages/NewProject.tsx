import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { errorMessage } from "../api/client";
import SkillSelector from "../components/SkillSelector";
import { useToast } from "../components/Toast";
import {
  PROJECT_TYPES,
  PROJECT_TYPE_LABELS,
  ROLE_CATEGORIES,
  categoryLabel,
} from "../lib/format";
import type { ProjectType, RoleCategory, Skill } from "../types";

type SlotDraft = {
  key: string;
  title: string;
  category: RoleCategory;
  hrs_per_week: number;
  skill_ids: number[];
};

function newSlot(): SlotDraft {
  return {
    key: crypto.randomUUID(),
    title: "",
    category: "backend",
    hrs_per_week: 5,
    skill_ids: [],
  };
}

export default function NewProject() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const toast = useToast();

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [type, setType] = useState<ProjectType>("hackathon");
  const [maxMembers, setMaxMembers] = useState(4);
  const [slots, setSlots] = useState<SlotDraft[]>([newSlot()]);
  const [formError, setFormError] = useState<string | null>(null);

  const categoriesQuery = useQuery({
    queryKey: ["skill-categories"],
    queryFn: () => api.listSkillCategories(),
  });
  const categories = categoriesQuery.data ?? [];
  const allSkills = categories.flatMap((category) => category.skills);

  const createMutation = useMutation({
    mutationFn: () =>
      api.createProject({
        title: title.trim(),
        description: description.trim(),
        type,
        max_members: maxMembers,
        role_slots: slots.map((slot) => ({
          title: slot.title.trim(),
          category: slot.category,
          hrs_per_week: slot.hrs_per_week,
          skill_ids: slot.skill_ids,
        })),
      }),
    onSuccess: (project) => {
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
      void queryClient.invalidateQueries({ queryKey: ["my-projects"] });
      toast.push("Project posted.", "success");
      navigate(`/projects/${project.id}`);
    },
    onError: (error) => {
      const message = errorMessage(error);
      setFormError(message);
      toast.push(message, "error");
    },
  });

  async function createSkill(name: string): Promise<Skill> {
    const skill = await api.createSkill(name);
    await queryClient.invalidateQueries({ queryKey: ["skill-categories"] });
    await queryClient.invalidateQueries({ queryKey: ["skills"] });
    return skill;
  }

  function updateSlot(key: string, patch: Partial<SlotDraft>) {
    setSlots((current) =>
      current.map((slot) => (slot.key === key ? { ...slot, ...patch } : slot)),
    );
  }

  function removeSlot(key: string) {
    setSlots((current) => (current.length > 1 ? current.filter((slot) => slot.key !== key) : current));
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setFormError(null);

    if (!title.trim()) {
      setFormError("Project title is required.");
      return;
    }
    if (!description.trim()) {
      setFormError("Description is required.");
      return;
    }
    if (slots.some((slot) => !slot.title.trim())) {
      setFormError("Every role slot needs a title.");
      return;
    }
    if (slots.length + 1 > maxMembers) {
      setFormError("The owner plus role slots must fit within the team size.");
      return;
    }
    createMutation.mutate();
  }

  const totalSeats = slots.length + 1;

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <Link to="/projects" className="text-sm font-semibold text-brand-700 hover:underline">
        ← Back to browse
      </Link>
      <h1 className="mt-3 text-2xl font-bold tracking-tight text-slate-900">Post a Project</h1>
      <p className="mt-1 text-sm text-slate-600">
        Describe the project and the specific roles your team still needs.
      </p>

      <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
        <section className="card space-y-4 p-6">
          <h2 className="text-lg font-semibold text-slate-900">Project basics</h2>

          <div>
            <label className="label" htmlFor="project-title">
              Title
            </label>
            <input
              id="project-title"
              className="input"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              maxLength={120}
              required
            />
          </div>

          <div>
            <label className="label" htmlFor="project-description">
              Description
            </label>
            <textarea
              id="project-description"
              className="input min-h-32"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              maxLength={5000}
              required
            />
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label" htmlFor="project-type">
                Project type
              </label>
              <select
                id="project-type"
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
              <label className="label" htmlFor="project-max-members">
                Max team members
              </label>
              <input
                id="project-max-members"
                className="input"
                type="number"
                min={2}
                max={12}
                value={maxMembers}
                onChange={(event) => setMaxMembers(Number(event.target.value))}
              />
              <p className="mt-1 text-xs text-slate-500">
                You + {slots.length} role{slots.length === 1 ? "" : "s"} = {totalSeats} seat
                {totalSeats === 1 ? "" : "s"}
              </p>
            </div>
          </div>
        </section>

        <section className="card space-y-4 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-semibold text-slate-900">Role slots</h2>
              <p className="text-sm text-slate-600">At least one role is required.</p>
            </div>
            <button
              type="button"
              className="btn-secondary"
              disabled={slots.length + 2 > maxMembers}
              onClick={() => setSlots((current) => [...current, newSlot()])}
            >
              + Add role
            </button>
          </div>

          <div className="space-y-4">
            {slots.map((slot, index) => (
              <fieldset key={slot.key} className="rounded-xl border border-slate-200 p-4">
                <legend className="px-1 text-sm font-semibold text-slate-700">
                  Role {index + 1}
                </legend>

                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="label" htmlFor={`slot-title-${slot.key}`}>
                      Title
                    </label>
                    <input
                      id={`slot-title-${slot.key}`}
                      className="input"
                      value={slot.title}
                      onChange={(event) => updateSlot(slot.key, { title: event.target.value })}
                      maxLength={100}
                      placeholder="e.g. Backend Developer"
                      required
                    />
                  </div>
                  <div>
                    <label className="label" htmlFor={`slot-category-${slot.key}`}>
                      Category
                    </label>
                    <select
                      id={`slot-category-${slot.key}`}
                      className="input"
                      value={slot.category}
                      onChange={(event) =>
                        updateSlot(slot.key, { category: event.target.value as RoleCategory })
                      }
                    >
                      {ROLE_CATEGORIES.map((category) => (
                        <option key={category} value={category}>
                          {categoryLabel(category)}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="mt-3 grid gap-3 sm:grid-cols-[160px_1fr]">
                  <div>
                    <label className="label" htmlFor={`slot-hours-${slot.key}`}>
                      Hours / week
                    </label>
                    <input
                      id={`slot-hours-${slot.key}`}
                      className="input"
                      type="number"
                      min={1}
                      max={40}
                      value={slot.hrs_per_week}
                      onChange={(event) =>
                        updateSlot(slot.key, { hrs_per_week: Number(event.target.value) })
                      }
                    />
                  </div>
                  <div>
                    <SkillSelector
                      label={`Required skills for role ${index + 1}`}
                      skills={allSkills}
                      categories={categories}
                      selectedIds={slot.skill_ids}
                      onChange={(ids) => updateSlot(slot.key, { skill_ids: ids })}
                      onCreate={createSkill}
                    />
                  </div>
                </div>

                {slots.length > 1 ? (
                  <div className="mt-3 text-right">
                    <button
                      type="button"
                      className="text-sm font-semibold text-red-600 hover:underline"
                      onClick={() => removeSlot(slot.key)}
                    >
                      Remove role
                    </button>
                  </div>
                ) : null}
              </fieldset>
            ))}
          </div>
        </section>

        {formError ? (
          <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700" role="alert">
            {formError}
          </p>
        ) : null}

        <div className="flex flex-wrap items-center justify-end gap-3">
          <Link to="/projects" className="btn-secondary">
            Cancel
          </Link>
          <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
            {createMutation.isPending ? "Posting…" : "Post Project"}
          </button>
        </div>
      </form>
    </div>
  );
}
