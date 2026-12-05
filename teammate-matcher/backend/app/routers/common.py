"""Small shared helpers for project/role routers."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Project, Skill, User


def get_project_or_404(db: Session, project_id: uuid.UUID) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def require_project_owner(project: Project, user: User) -> None:
    # Authorization is relationship-based: owner_id, never a global role.
    if project.owner_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the project owner can do this",
        )


def resolve_skills(db: Session, skill_ids: list[uuid.UUID]) -> dict[uuid.UUID, Skill]:
    unique_ids = list(dict.fromkeys(skill_ids))
    if not unique_ids:
        return {}

    skills = list(db.scalars(select(Skill).where(Skill.id.in_(unique_ids))).all())
    found = {skill.id: skill for skill in skills}
    missing = [str(skill_id) for skill_id in unique_ids if skill_id not in found]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": "Unknown skill ids", "missing": missing},
        )
    return found
