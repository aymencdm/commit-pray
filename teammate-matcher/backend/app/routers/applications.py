"""Applications: apply, list, withdraw, accept, decline."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from ..enums import ApplicationStatus, ProjectStatus, SlotStatus
from ..matching import as_match_project, as_match_slot, as_match_user, compute_match
from ..models import Application, ProjectMember, RoleSlot, User
from ..schemas import (
    ApplicationCreate,
    ApplicationOut,
    IncomingApplicationOut,
    MatchBreakdown,
    PublicUserOut,
)
from ..security import get_current_user, get_db
from .common import get_project_or_404, require_project_owner

router = APIRouter(tags=["applications"])


def _application_out(application: Application) -> ApplicationOut:
    slot = application.role_slot
    project = slot.project
    return ApplicationOut(
        id=application.id,
        role_slot_id=slot.id,
        role_title=slot.title,
        project_id=project.id,
        project_title=project.title,
        applicant_id=application.applicant_id,
        pitch=application.pitch,
        link=application.link,
        status=application.status,
        score=application.score,
        breakdown=MatchBreakdown(**application.breakdown),
        created_at=application.created_at,
    )


def _incoming_out(application: Application) -> IncomingApplicationOut:
    return IncomingApplicationOut(
        **_application_out(application).model_dump(),
        applicant=PublicUserOut.model_validate(application.applicant),
    )


@router.post(
    "/roles/{role_id}/apply",
    response_model=ApplicationOut,
    status_code=status.HTTP_201_CREATED,
)
def apply_to_role(
    role_id: uuid.UUID,
    payload: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationOut:
    slot = db.get(RoleSlot, role_id)
    if slot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role slot not found")

    project = slot.project
    if project.owner_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You cannot apply to your own project",
        )
    if project.status == ProjectStatus.closed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This project is closed",
        )
    if project.status == ProjectStatus.full:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This project is already full",
        )
    if slot.status != SlotStatus.open:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This role is not open",
        )

    existing = db.scalar(
        select(Application).where(
            Application.role_slot_id == slot.id,
            Application.applicant_id == current_user.id,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already applied to this role",
        )

    # The score is computed once at apply time and stored with the application.
    match = compute_match(
        as_match_user(current_user),
        as_match_slot(slot),
        as_match_project(project),
    )
    application = Application(
        role_slot_id=slot.id,
        applicant_id=current_user.id,
        pitch=payload.pitch,
        link=str(payload.link) if payload.link is not None else None,
        status=ApplicationStatus.pending,
        score=match["score"],
        breakdown=match,
    )
    db.add(application)
    try:
        db.commit()
    except IntegrityError:
        # Unique(role_slot_id, applicant_id) is the last line of defence
        # against two simultaneous apply requests.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already applied to this role",
        ) from None

    db.refresh(application)
    return _application_out(application)


@router.get("/applications/mine", response_model=list[ApplicationOut])
def my_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ApplicationOut]:
    statement = (
        select(Application)
        .where(Application.applicant_id == current_user.id)
        .options(joinedload(Application.role_slot).joinedload(RoleSlot.project))
        .order_by(Application.created_at.desc())
    )
    return [_application_out(application) for application in db.scalars(statement).all()]


@router.delete("/applications/{application_id}", response_model=ApplicationOut)
def withdraw_application(
    application_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationOut:
    application = db.get(Application, application_id)
    # 404, not 403: do not reveal that another user's application exists.
    if application is None or application.applicant_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Application not found"
        )

    if application.status != ApplicationStatus.pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending applications can be withdrawn",
        )

    application.status = ApplicationStatus.withdrawn
    db.commit()
    db.refresh(application)
    return _application_out(application)


@router.get(
    "/projects/{project_id}/applications",
    response_model=list[IncomingApplicationOut],
)
def project_applications(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[IncomingApplicationOut]:
    project = get_project_or_404(db, project_id)
    require_project_owner(project, current_user)

    statement = (
        select(Application)
        .join(RoleSlot, Application.role_slot_id == RoleSlot.id)
        .where(RoleSlot.project_id == project.id)
        .options(
            joinedload(Application.role_slot).joinedload(RoleSlot.project),
        )
        .order_by(Application.score.desc(), Application.created_at.desc())
    )
    return [_incoming_out(application) for application in db.scalars(statement).all()]


@router.post(
    "/applications/{application_id}/accept",
    response_model=IncomingApplicationOut,
)
def accept_application(
    application_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncomingApplicationOut:
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Application not found"
        )

    slot = application.role_slot
    project = slot.project
    require_project_owner(project, current_user)

    if project.status == ProjectStatus.closed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This project is closed",
        )
    if application.status != ApplicationStatus.pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending applications can be accepted",
        )
    if slot.status != SlotStatus.open:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This role slot is not open",
        )
    if len(project.members) >= project.max_members:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The team is already full",
        )

    # Single transaction: accept, fill the slot, add the member, auto-decline
    # other pending applicants to this slot, then recompute the project status.
    application.status = ApplicationStatus.accepted
    slot.status = SlotStatus.filled
    slot.filled_by_user_id = application.applicant_id

    if all(member.user_id != application.applicant_id for member in project.members):
        project.members.append(
            ProjectMember(user_id=application.applicant_id, role_slot_id=slot.id)
        )

    other_pending = db.scalars(
        select(Application).where(
            Application.role_slot_id == slot.id,
            Application.id != application.id,
            Application.status == ApplicationStatus.pending,
        )
    ).all()
    for other in other_pending:
        other.status = ApplicationStatus.declined

    open_slots = [item for item in project.role_slots if item.status == SlotStatus.open]
    if not open_slots or len(project.members) >= project.max_members:
        project.status = ProjectStatus.full

    try:
        db.commit()
    except IntegrityError:
        # A concurrent accept won the race (ProjectMember composite PK).
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This application was already processed",
        ) from None

    db.refresh(application)
    return _incoming_out(application)


@router.post(
    "/applications/{application_id}/decline",
    response_model=IncomingApplicationOut,
)
def decline_application(
    application_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncomingApplicationOut:
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Application not found"
        )

    require_project_owner(application.role_slot.project, current_user)

    if application.status != ApplicationStatus.pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending applications can be declined",
        )

    application.status = ApplicationStatus.declined
    db.commit()
    db.refresh(application)
    return _incoming_out(application)
