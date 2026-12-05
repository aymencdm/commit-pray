"""Match endpoints: recommended slots and a single role breakdown."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from ..enums import ProjectStatus, SlotStatus
from ..matching import as_match_project, as_match_slot, as_match_user, compute_match
from ..models import Application, Project, RoleSlot, User
from ..schemas import MatchBreakdown, RecommendedSlotOut, SkillOut
from ..security import get_current_user, get_db

router = APIRouter(tags=["matches"])


@router.get("/matches/recommended", response_model=list[RecommendedSlotOut])
def recommended_slots(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[RecommendedSlotOut]:
    already_applied = select(Application.role_slot_id).where(
        Application.applicant_id == current_user.id
    )

    statement = (
        select(RoleSlot)
        .join(Project, RoleSlot.project_id == Project.id)
        .where(
            RoleSlot.status == SlotStatus.open,
            Project.status == ProjectStatus.active,
            Project.owner_id != current_user.id,
            ~RoleSlot.id.in_(already_applied),
        )
        .options(selectinload(RoleSlot.skills), joinedload(RoleSlot.project))
    )

    user_input = as_match_user(current_user)
    results: list[RecommendedSlotOut] = []
    for slot in db.scalars(statement).all():
        project = slot.project
        match = compute_match(user_input, as_match_slot(slot), as_match_project(project))
        results.append(
            RecommendedSlotOut(
                project_id=project.id,
                project_title=project.title,
                project_type=project.type,
                role_slot_id=slot.id,
                role_title=slot.title,
                category=slot.category,
                hrs_per_week=slot.hrs_per_week,
                skills=[SkillOut.model_validate(skill) for skill in slot.skills],
                match=MatchBreakdown(**match),
            )
        )

    results.sort(key=lambda item: (-item.match.score, item.project_title.casefold()))
    return results[:10]


@router.get("/roles/{role_id}/match", response_model=MatchBreakdown)
def match_for_role(
    role_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MatchBreakdown:
    slot = db.get(RoleSlot, role_id)
    if slot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role slot not found")

    if slot.project.owner_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You lead this project",
        )
    if slot.status != SlotStatus.open:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This role is not open",
        )

    match = compute_match(
        as_match_user(current_user),
        as_match_slot(slot),
        as_match_project(slot.project),
    )
    return MatchBreakdown(**match)
