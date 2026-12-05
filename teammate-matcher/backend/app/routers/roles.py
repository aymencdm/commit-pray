"""Role-slot management. All routes are owner-only."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..enums import SlotStatus
from ..models import RoleSlot, User
from ..schemas import RoleSlotCreate, RoleSlotOut, RoleSlotUpdate
from ..security import get_current_user, get_db
from .common import get_project_or_404, require_project_owner, resolve_skills

router = APIRouter(tags=["roles"])


@router.post(
    "/projects/{project_id}/roles",
    response_model=RoleSlotOut,
    status_code=status.HTTP_201_CREATED,
)
def add_role(
    project_id: uuid.UUID,
    payload: RoleSlotCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RoleSlot:
    project = get_project_or_404(db, project_id)
    require_project_owner(project, current_user)

    if len(project.role_slots) + 2 > project.max_members:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Adding this role would exceed max_members",
        )

    skills = resolve_skills(db, payload.skill_ids)
    slot = RoleSlot(
        project_id=project.id,
        title=payload.title,
        category=payload.category,
        hrs_per_week=payload.hrs_per_week,
        status=SlotStatus.open,
    )
    slot.skills = [skills[skill_id] for skill_id in payload.skill_ids]

    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot


@router.put("/roles/{role_id}", response_model=RoleSlotOut)
def update_role(
    role_id: uuid.UUID,
    payload: RoleSlotUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RoleSlot:
    slot = db.get(RoleSlot, role_id)
    if slot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role slot not found")

    require_project_owner(slot.project, current_user)

    data = payload.model_dump(exclude_unset=True)

    if slot.status == SlotStatus.filled and "status" in data:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A filled role slot cannot change status",
        )

    if "skill_ids" in data:
        skill_ids = data.pop("skill_ids")
        if skill_ids is not None:
            skills = resolve_skills(db, skill_ids)
            slot.skills = [skills[skill_id] for skill_id in skill_ids]

    for field_name, value in data.items():
        setattr(slot, field_name, value)

    db.commit()
    db.refresh(slot)
    return slot
