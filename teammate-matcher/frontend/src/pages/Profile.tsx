import { useEffect, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { errorMessage } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import Avatar from "../components/Avatar";
import SkillSelector from "../components/SkillSelector";
import { useToast } from "../components/Toast";
import {
  AVAILABILITY_LABELS,
  PROJECT_TYPES,
  PROJECT_TYPE_LABELS,
} from "../lib/format";
import type { AvailabilityStatus, ProjectType, Skill } from "../types";

export default function Profile() {
  const { user, refreshUser } = useAuth();
  const queryClient = useQueryClient();
  const toast = useToast();

  const [name, setName] = useState("");
  const [major, setMajor] = useState("");
  const [availability, setAvailability] = useState<AvailabilityStatus>("looking_for_team");
  const [weeklyHours, setWeeklyHours] = useState(0);
  const [motivations, setMotivations] = useState<ProjectType[]>([]);
  const [portfolio, setPortfolio] = useState("");
  const [github, setGithub] = useState("");
  const [selectedSkillIds, setSelectedSkillIds] = useState<number[]>([]);
  const [selectedCategoryIds, setSelectedCategoryIds] = useState<number[]>([]);
  const [formError, setFormError] = useState<string | null>(null);

  const categoriesQuery = useQuery({
    queryKey: ["skill-categories"],
    queryFn: () => api.listSkillCategories(),
  });
  const categories = categoriesQuery.data ?? [];
  const allSkills = categories.flatMap((category) => category.skills);

  useEffect(() => {
    if (!user) return;
    setName(user.name);
    setMajor(user.major ?? "");
    setAvailability(user.availability_status);
    setWeeklyHours(user.weekly_hours);
    setMotivations(user.motivations);
    setPortfolio(user.portfolio_url ?? "");
    setGithub(user.github_url ?? "");
    setSelectedSkillIds(user.skills.map((skill) => skill.id));
    setSelectedCategoryIds(user.skill_categories.map((category) => category.id));
  }, [user]);

  const saveMutation = useMutation({
    mutationFn: async () => {
      await api.updateProfile({
        name: name.trim(),
        major: major.trim() || null,
        availability_status: availability,
        weekly_hours: weeklyHours,
        motivations,
        portfolio_url: portfolio.trim() || null,
        github_url: github.trim() || null,
      });
      await api.replaceSkills(selectedSkillIds);
      return api.replaceSkillCategories(selectedCategoryIds);
    },
    onSuccess: async () => {
      await refreshUser();
      await queryClient.invalidateQueries({ queryKey: ["skills"] });
      toast.push("Profile saved.", "success");
    },
    onError: (error) => {
      setFormError(errorMessage(error));
      toast.push(errorMessage(error), "error");
    },
  });

  async function createSkill(nameToCreate: string): Promise<Skill> {
    const skill = await api.createSkill(nameToCreate);
    await queryClient.invalidateQueries({ queryKey: ["skill-categories"] });
    await queryClient.invalidateQueries({ queryKey: ["skills"] });
    return skill;
  }

  function toggleMotivation(type: ProjectType) {
    setMotivations((current) =>
      current.includes(type) ? current.filter((item) => item !== type) : [...current, type],
    );
  }

  function toggleCategory(categoryId: number) {
    setSelectedCategoryIds((current) =>
      current.includes(categoryId)
        ? current.filter((id) => id !== categoryId)
        : [...current, categoryId],
    );
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setFormError(null);

    if (!name.trim()) {
      setFormError("Name is required.");
      return;
    }
    if (weeklyHours < 0 || weeklyHours > 168) {
      setFormError("Weekly hours must be between 0 and 168.");
      return;
    }
    saveMutation.mutate();
  }

  if (!user) return null;

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <div className="flex flex-wrap items-center gap-4">
        <Avatar name={user.name} size="lg" />
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">My Profile</h1>
          <p className="text-sm text-slate-600">
            @{user.username} · {user.email}
            {user.is_guest ? " · demo guest account" : ""}
          </p>
        </div>
      </div>

      <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
        <section className="card space-y-4 p-6">
          <h2 className="text-lg font-semibold text-slate-900">Basics</h2>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label" htmlFor="profile-name">
                Name
              </label>
              <input
                id="profile-name"
                className="input"
                value={name}
                onChange={(event) => setName(event.target.value)}
                maxLength={100}
                required
              />
            </div>
            <div>
              <label className="label" htmlFor="profile-major">
                Major
              </label>
              <input
                id="profile-major"
                className="input"
                value={major}
                onChange={(event) => setMajor(event.target.value)}
                maxLength={120}
              />
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label" htmlFor="profile-availability">
                Availability status
              </label>
              <select
                id="profile-availability"
                className="input"
                value={availability}
                onChange={(event) => setAvailability(event.target.value as AvailabilityStatus)}
              >
                {Object.entries(AVAILABILITY_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="label" htmlFor="profile-hours">
                Weekly hours available
              </label>
              <input
                id="profile-hours"
                className="input"
                type="number"
                min={0}
                max={168}
                value={weeklyHours}
                onChange={(event) => setWeeklyHours(Number(event.target.value))}
              />
            </div>
          </div>
        </section>

        <section className="card space-y-4 p-6">
          <h2 className="text-lg font-semibold text-slate-900">Skill categories</h2>
          <p className="text-sm text-slate-600">
            Select categories created by an admin. A category covers all of its subskills when
            matching against role requirements.
          </p>
          {categoriesQuery.isLoading ? (
            <p className="text-sm text-slate-500">Loading categories…</p>
          ) : (
            <div className="grid gap-3 sm:grid-cols-2">
              {(categoriesQuery.data ?? []).map((category) => {
                const active = selectedCategoryIds.includes(category.id);
                return (
                  <button
                    key={category.id}
                    type="button"
                    aria-pressed={active}
                    onClick={() => toggleCategory(category.id)}
                    className={`rounded-xl border p-3 text-left transition ${
                      active
                        ? "border-brand-500 bg-brand-50 ring-1 ring-brand-500"
                        : "border-slate-200 bg-white hover:border-slate-300"
                    }`}
                  >
                    <span className="block text-sm font-semibold text-slate-900">
                      {category.name}
                    </span>
                    <span className="mt-1 block text-xs text-slate-500">
                      {category.skills.length > 0
                        ? category.skills.map((skill) => skill.name).join(", ")
                        : "No subskills yet"}
                    </span>
                  </button>
                );
              })}
            </div>
          )}
        </section>

        <section className="card space-y-4 p-6">
          <h2 className="text-lg font-semibold text-slate-900">Specific skills</h2>
          <p className="text-sm text-slate-600">
            Add individual subskills, including new ones created by an admin.
          </p>
          <SkillSelector
            skills={allSkills}
            categories={categories}
            selectedIds={selectedSkillIds}
            onChange={setSelectedSkillIds}
            onCreate={createSkill}
          />
        </section>

        <section className="card space-y-4 p-6">
          <h2 className="text-lg font-semibold text-slate-900">What motivates you?</h2>
          <p className="text-sm text-slate-600">
            Motivation is 15% of the match score, so pick everything that genuinely applies.
          </p>
          <div className="grid gap-3 sm:grid-cols-2">
            {PROJECT_TYPES.map((type) => {
              const active = motivations.includes(type);
              return (
                <button
                  key={type}
                  type="button"
                  aria-pressed={active}
                  onClick={() => toggleMotivation(type)}
                  className={`rounded-xl border p-4 text-left transition ${
                    active
                      ? "border-brand-500 bg-brand-50 ring-1 ring-brand-500"
                      : "border-slate-200 bg-white hover:border-slate-300"
                  }`}
                >
                  <span className="block text-sm font-semibold text-slate-900">
                    {PROJECT_TYPE_LABELS[type]}
                  </span>
                  <span className="mt-1 block text-xs text-slate-500">
                    {active ? "Selected" : "Click to select"}
                  </span>
                </button>
              );
            })}
          </div>
        </section>

        <section className="card space-y-4 p-6">
          <h2 className="text-lg font-semibold text-slate-900">Links</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label" htmlFor="profile-portfolio">
                Portfolio URL <span className="font-normal text-slate-400">(optional)</span>
              </label>
              <input
                id="profile-portfolio"
                className="input"
                type="url"
                value={portfolio}
                onChange={(event) => setPortfolio(event.target.value)}
                placeholder="https://"
              />
            </div>
            <div>
              <label className="label" htmlFor="profile-github">
                GitHub <span className="font-normal text-slate-400">(optional)</span>
              </label>
              <input
                id="profile-github"
                className="input"
                type="url"
                value={github}
                onChange={(event) => setGithub(event.target.value)}
                placeholder="https://github.com/you"
              />
            </div>
          </div>
        </section>

        {formError ? (
          <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700" role="alert">
            {formError}
          </p>
        ) : null}

        <div className="flex items-center justify-end gap-3">
          <button type="submit" className="btn-primary" disabled={saveMutation.isPending}>
            {saveMutation.isPending ? "Saving…" : "Save Profile"}
          </button>
        </div>
      </form>
    </div>
  );
}
