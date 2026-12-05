"""Explainable matching and gap analysis.

This module is pure: it works on small dataclasses and never touches the database.
Routers build the inputs from ORM objects with the `as_match_*` helpers.
"""

from dataclasses import dataclass

WEIGHT_SKILLS = 0.60
WEIGHT_AVAILABILITY = 0.25
WEIGHT_MOTIVATION = 0.15


@dataclass(frozen=True)
class MatchUser:
    weekly_hours: int
    motivations: tuple[str, ...] = ()
    skills: tuple[str, ...] = ()


@dataclass(frozen=True)
class MatchSlot:
    hrs_per_week: int
    required_skills: tuple[str, ...] = ()


@dataclass(frozen=True)
class MatchProject:
    type: str


@dataclass(frozen=True)
class GapSlot:
    category: str
    required_skills: tuple[str, ...] = ()


@dataclass(frozen=True)
class GapProject:
    open_slots: tuple[GapSlot, ...] = ()
    member_skills: tuple[str, ...] = ()


def user_effective_skills(user) -> tuple[str, ...]:
    """Explicit skills plus every subskill in the user's selected categories."""
    names = {skill.name for skill in user.skills}
    for category in getattr(user, "skill_categories", []) or []:
        names.update(skill.name for skill in category.skills)
    return tuple(sorted(names))


def as_match_user(user) -> MatchUser:
    return MatchUser(
        weekly_hours=user.weekly_hours,
        motivations=tuple(user.motivations or []),
        skills=user_effective_skills(user),
    )


def as_match_slot(slot) -> MatchSlot:
    return MatchSlot(
        hrs_per_week=slot.hrs_per_week,
        required_skills=tuple(skill.name for skill in slot.skills),
    )


def as_match_project(project) -> MatchProject:
    project_type = project.type.value if hasattr(project.type, "value") else str(project.type)
    return MatchProject(type=project_type)


def compute_match(user: MatchUser, slot: MatchSlot, project: MatchProject) -> dict:
    user_skills = {skill.casefold() for skill in user.skills}
    required = list(slot.required_skills)
    matched = [skill for skill in required if skill.casefold() in user_skills]
    missing = [skill for skill in required if skill.casefold() not in user_skills]

    skills_score = (len(matched) / len(required)) if required else 1.0
    availability_score = (
        min(1.0, user.weekly_hours / slot.hrs_per_week) if slot.hrs_per_week > 0 else 0.0
    )
    motivation_ok = project.type in set(user.motivations)
    motivation_score = 1.0 if motivation_ok else 0.0

    score = round(
        100
        * (
            WEIGHT_SKILLS * skills_score
            + WEIGHT_AVAILABILITY * availability_score
            + WEIGHT_MOTIVATION * motivation_score
        )
    )

    if required:
        skills_text = f"Covers {len(matched)}/{len(required)} required skills"
        if missing:
            skills_text += f" (missing: {', '.join(missing)})"
    else:
        skills_text = "No specific skills required"

    if availability_score >= 1.0:
        availability_text = (
            f"{user.weekly_hours}h/wk covers the {slot.hrs_per_week}h/wk needed"
        )
    else:
        availability_text = (
            f"{user.weekly_hours}h/wk is below the {slot.hrs_per_week}h/wk needed"
        )

    if motivation_ok:
        explanation = (
            f"{skills_text}, {availability_text}, and you both want a {project.type}."
        )
    else:
        explanation = (
            f"{skills_text}, {availability_text}. "
            f"Your motivations do not include {project.type}."
        )

    return {
        "score": score,
        "skills_matched": matched,
        "skills_missing": missing,
        "availability_ok": availability_score >= 1.0,
        "hours_needed": slot.hrs_per_week,
        "hours_available": user.weekly_hours,
        "motivation_ok": motivation_ok,
        "explanation": explanation,
    }


def compute_gap(project: GapProject) -> dict:
    categories: list[str] = []
    for slot in project.open_slots:
        if slot.category not in categories:
            categories.append(slot.category)

    covered = {skill.casefold() for skill in project.member_skills}
    missing_skills: list[str] = []
    for slot in project.open_slots:
        for skill in slot.required_skills:
            if skill.casefold() not in covered and skill not in missing_skills:
                missing_skills.append(skill)

    return {"missing_categories": categories, "missing_skills": missing_skills}
