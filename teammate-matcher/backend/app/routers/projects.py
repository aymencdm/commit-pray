"""Project CRUD, browse filters, and project detail with gap analysis."""


from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from ..enums import ProjectStatus, ProjectType, RoleCategory, SlotStatus
from ..matching import (
    GapProject,
    GapSlot,
    as_match_project,
    as_match_slot,
    as_match_user,
    compute_gap,
    compute_match,
    user_effective_skills,
)
from ..models import Application, Project, ProjectMember, RoleSlot, Skill, User
from ..schemas import (
    BestMatchOut,
    MatchBreakdown,
    ProjectCardOut,
    ProjectCreate,
    ProjectDetailOut,
    ProjectUpdate,
    PublicUserOut,
    RoleSlotOut,
    TeamMemberOut,
)
from ..security import get_current_user, get_db
from .common import get_project_or_404, require_project_owner, resolve_skills

router = APIRouter(prefix="/projects", tags=["projects"])

HOUR_BUCKETS: dict[str, tuple[int, int]] = {
    "0-5": (0, 5),
    "6-10": (6, 10),
    "11-20": (11, 20),
    "20+": (20, 40),
}


def _csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def _parse_skill_ids(value: str | None) -> list[int]:
    result: list[int] = []
    for part in _csv(value):
        try:
            result.append(int(part))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid skill id: {part}",
            ) from None
    return list(dict.fromkeys(result))


def _parse_types(value: str | None) -> list[ProjectType]:
    result: list[ProjectType] = []
    for part in _csv(value):
        try:
            result.append(ProjectType(part))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid project type: {part}",
            ) from None
    return result


def _parse_hours(value: str | None) -> list[tuple[int, int]]:
    result: list[tuple[int, int]] = []
    for part in _csv(value):
        if part not in HOUR_BUCKETS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid hours bucket: {part}",
            )
        result.append(HOUR_BUCKETS[part])
    return result


def _open_slots(project: Project) -> list[RoleSlot]:
    return [slot for slot in project.role_slots if slot.status == SlotStatus.open]


def _project_card(project: Project, current_user: User) -> ProjectCardOut:
    open_slots = _open_slots(project)
    best_match: BestMatchOut | None = None

    if project.owner_id != current_user.id:
        user_input = as_match_user(current_user)
        project_input = as_match_project(project)
        for slot in open_slots:
            match = compute_match(user_input, as_match_slot(slot), project_input)
            if best_match is None or match["score"] > best_match.score:
                best_match = BestMatchOut(
                    role_slot_id=slot.id,
                    role_title=slot.title,
                    score=match["score"],
                )

    skill_names = list(
        dict.fromkeys(skill.name for slot in open_slots for skill in slot.skills)
    )

    return ProjectCardOut(
        id=project.id,
        title=project.title,
        description=project.description,
        type=project.type,
        status=project.status,
        max_members=project.max_members,
        member_count=len(project.members),
        open_role_count=len(open_slots),
        open_roles=[slot.title for slot in open_slots],
        skills=skill_names,
        best_match=best_match,
        created_at=project.created_at,
    )


def _project_detail(project: Project, current_user: User, db: Session) -> ProjectDetailOut:
    open_slots = _open_slots(project)

    member_skills: list[str] = []
    for member in project.members:
        for skill_name in user_effective_skills(member.user):
            if skill_name not in member_skills:
                member_skills.append(skill_name)

    gap = compute_gap(
        GapProject(
            open_slots=tuple(
                GapSlot(
                    category=slot.category.value,
                    required_skills=tuple(skill.name for skill in slot.skills),
                )
                for slot in open_slots
            ),
            member_skills=tuple(member_skills),
        )
    )

    slot_ids = [slot.id for slot in project.role_slots]
    my_applications = (
        db.scalars(
            select(Application).where(
                Application.applicant_id == current_user.id,
                Application.role_slot_id.in_(slot_ids),
            )
        ).all()
        if slot_ids
        else []
    )
    my_status_by_slot = {
        application.role_slot_id: application.status for application in my_applications
    }

    user_input = as_match_user(current_user)
    project_input = as_match_project(project)
    role_slot_outputs: list[RoleSlotOut] = []
    for slot in project.role_slots:
        slot_out = RoleSlotOut.model_validate(slot)
        match = None
        if slot.status == SlotStatus.open and project.owner_id != current_user.id:
            match = MatchBreakdown(
                **compute_match(user_input, as_match_slot(slot), project_input)
            )
        role_slot_outputs.append(
            slot_out.model_copy(
                update={
                    "my_match": match,
                    "my_application_status": my_status_by_slot.get(slot.id),
                }
            )
        )

    members = [
        TeamMemberOut(
            user_id=member.user_id,
            name=member.user.name,
            major=member.user.major,
            role_slot_id=member.role_slot_id,
            role_title=next(
                (
                    slot.title
                    for slot in project.role_slots
                    if slot.id == member.role_slot_id
                ),
                None,
            ),
        )
        for member in project.members
    ]

    return ProjectDetailOut(
        id=project.id,
        title=project.title,
        description=project.description,
        type=project.type,
        status=project.status,
        max_members=project.max_members,
        member_count=len(project.members),
        created_at=project.created_at,
        owner=PublicUserOut.model_validate(project.owner),
        members=members,
        role_slots=role_slot_outputs,
        missing_categories=[RoleCategory(value) for value in gap["missing_categories"]],
        missing_skills=gap["missing_skills"],
        is_owner=project.owner_id == current_user.id,
    )


@router.get("", response_model=list[ProjectCardOut])
def list_projects(
    q: str | None = Query(default=None, max_length=120),
    skills: str | None = Query(default=None),
    hours: str | None = Query(default=None),
    type: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProjectCardOut]:
    skill_ids = _parse_skill_ids(skills)
    project_types = _parse_types(type)
    hour_ranges = _parse_hours(hours)

    statement = select(Project).where(Project.status != ProjectStatus.closed)

    if q:
        pattern = f"%{q}%"
        statement = statement.where(
            or_(Project.title.ilike(pattern), Project.description.ilike(pattern))
        )
    if project_types:
        statement = statement.where(Project.type.in_(project_types))

    slot_conditions = [RoleSlot.status == SlotStatus.open]
    if skill_ids:
        slot_conditions.append(RoleSlot.skills.any(Skill.id.in_(skill_ids)))
    if hour_ranges:
        slot_conditions.append(
            or_(
                *[
                    RoleSlot.hrs_per_week.between(low, high)
                    for low, high in hour_ranges
                ]
            )
        )
    if skill_ids or hour_ranges:
        # The same open slot must satisfy the skill and hours filters.
        statement = statement.where(
            Project.id.in_(select(RoleSlot.project_id).where(*slot_conditions))
        )

    statement = (
        statement.options(
            selectinload(Project.members),
            selectinload(Project.role_slots).selectinload(RoleSlot.skills),
        )
        .order_by(Project.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    projects = db.scalars(statement).all()
    return [_project_card(project, current_user) for project in projects]


@router.post("", response_model=ProjectDetailOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectDetailOut:
    all_skill_ids = [skill_id for slot in payload.role_slots for skill_id in slot.skill_ids]
    skills = resolve_skills(db, all_skill_ids)

    project = Project(
        owner_id=current_user.id,
        title=payload.title,
        description=payload.description,
        type=payload.type,
        max_members=payload.max_members,
        status=ProjectStatus.active,
    )
    # The owner is a member from the start.
    project.members.append(ProjectMember(user_id=current_user.id))

    for slot_data in payload.role_slots:
        slot = RoleSlot(
            title=slot_data.title,
            category=slot_data.category,
            hrs_per_week=slot_data.hrs_per_week,
            status=SlotStatus.open,
        )
        slot.skills = [skills[skill_id] for skill_id in slot_data.skill_ids]
        project.role_slots.append(slot)

    db.add(project)
    db.commit()
    db.refresh(project)
    return _project_detail(project, current_user, db)


@router.get("/mine", response_model=list[ProjectCardOut])
def my_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProjectCardOut]:
    statement = (
        select(Project)
        .where(Project.owner_id == current_user.id)
        .options(
            selectinload(Project.members),
            selectinload(Project.role_slots).selectinload(RoleSlot.skills),
        )
        .order_by(Project.created_at.desc())
    )
    return [_project_card(project, current_user) for project in db.scalars(statement).all()]


@router.get("/{project_id}", response_model=ProjectDetailOut)
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectDetailOut:
    project = get_project_or_404(db, project_id)
    return _project_detail(project, current_user, db)


@router.put("/{project_id}", response_model=ProjectDetailOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectDetailOut:
    project = get_project_or_404(db, project_id)
    require_project_owner(project, current_user)

    data = payload.model_dump(exclude_unset=True)

    if "max_members" in data:
        if data["max_members"] < len(project.role_slots) + 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="max_members cannot be smaller than the existing role slots plus the owner",
            )
        if data["max_members"] < len(project.members):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="max_members cannot be smaller than the current team",
            )

    for field_name, value in data.items():
        setattr(project, field_name, value)

    db.commit()
    db.refresh(project)
    return _project_detail(project, current_user, db)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    project = get_project_or_404(db, project_id)
    require_project_owner(project, current_user)
    db.delete(project)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
