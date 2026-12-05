import { useState } from "react";
import type { Skill, SkillCategory } from "../types";

export default function SkillSelector({
  skills,
  categories = [],
  selectedIds,
  onChange,
  onCreate,
  label = "Skills",
}: {
  skills: Skill[];
  categories?: SkillCategory[];
  selectedIds: number[];
  onChange: (ids: number[]) => void;
  onCreate?: (name: string) => Promise<Skill>;
  label?: string;
}) {
  const [customName, setCustomName] = useState("");
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selected = skills.filter((skill) => selectedIds.includes(skill.id));
  const available = skills.filter((skill) => !selectedIds.includes(skill.id));

  function addSkill(skillId: number) {
    if (skillId && !selectedIds.includes(skillId)) {
      onChange([...selectedIds, skillId]);
    }
  }

  function removeSkill(skillId: number) {
    onChange(selectedIds.filter((id) => id !== skillId));
  }

  async function addCustom() {
    const name = customName.trim();
    if (!name || !onCreate) return;
    setError(null);
    setCreating(true);
    try {
      const existing = skills.find(
        (skill) => skill.name.toLowerCase() === name.toLowerCase(),
      );
      const skill = existing ?? (await onCreate(name));
      if (!selectedIds.includes(skill.id)) {
        onChange([...selectedIds, skill.id]);
      }
      setCustomName("");
    } catch {
      setError("Could not add that skill tag.");
    } finally {
      setCreating(false);
    }
  }

  return (
    <div>
      <span className="label">{label}</span>

      <div className="flex flex-wrap gap-1.5">
        {selected.length === 0 ? (
          <span className="text-sm text-slate-500">No skills selected yet.</span>
        ) : (
          selected.map((skill) => (
            <span
              key={skill.id}
              className="inline-flex items-center gap-1 rounded-full border border-brand-200 bg-brand-50 px-2.5 py-1 text-xs font-medium text-brand-700"
            >
              {skill.name}
              <button
                type="button"
                onClick={() => removeSkill(skill.id)}
                className="rounded-full px-0.5 text-brand-500 hover:text-brand-700"
                aria-label={`Remove ${skill.name}`}
              >
                ×
              </button>
            </span>
          ))
        )}
      </div>

      <div className="mt-2 flex flex-col gap-2 sm:flex-row">
        <label className="sr-only" htmlFor={`skill-select-${label}`}>
          Add existing skill
        </label>
        <select
          id={`skill-select-${label}`}
          className="input"
          value=""
          onChange={(event) => {
            const skillId = Number(event.target.value);
            if (Number.isFinite(skillId) && skillId > 0) {
              addSkill(skillId);
            }
          }}
        >
          <option value="">Add an existing skill…</option>
          {(categories.length > 0
            ? categories
            : [{ id: 0, name: "All skills", skills: available }]
          ).map((category) => {
            const categorySkills = category.skills.filter((skill) =>
              available.some((availableSkill) => availableSkill.id === skill.id),
            );
            if (categorySkills.length === 0) return null;
            return (
              <optgroup key={category.id} label={category.name}>
                {categorySkills.map((skill) => (
                  <option key={skill.id} value={skill.id}>
                    {skill.name}
                  </option>
                ))}
              </optgroup>
            );
          })}
        </select>

        {onCreate ? (
          <div className="flex gap-2">
            <label className="sr-only" htmlFor={`skill-custom-${label}`}>
              New skill tag
            </label>
            <input
              id={`skill-custom-${label}`}
              className="input"
              value={customName}
              maxLength={40}
              onChange={(event) => setCustomName(event.target.value)}
              placeholder="New skill tag"
              onKeyDown={(event) => {
                if (event.key === "Enter") {
                  event.preventDefault();
                  void addCustom();
                }
              }}
            />
            <button
              type="button"
              className="btn-secondary shrink-0"
              onClick={() => void addCustom()}
              disabled={creating || !customName.trim()}
            >
              {creating ? "Adding…" : "Add +"}
            </button>
          </div>
        ) : null}
      </div>
      {error ? <p className="mt-1 text-xs text-red-600">{error}</p> : null}
    </div>
  );
}
