"""Admin-only endpoints: users, archives, admins, and the skill taxonomy."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from ..enums import UserRole
from ..models import Application, Project, ProjectMember, Skill, SkillCategory, User
from ..schemas import (
    AdminCreateRequest,
    AdminProjectSummary,
    AdminSkillCreate,
    AdminSkillUpdate,
    AdminUserDetailOut,
    AdminUserOut,
    SkillCategoryCreate,
    SkillCategoryOut,
    SkillCategoryUpdate,
    SkillOut,
)
from ..security import get_db, hash_password, require_admin
from ..config import get_settings

router = APIRouter(prefix="/admin", tags=["admin"])


def _get_user_or_404(db: Session, user_id: uuid.UUID) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


def _involved_project_ids(user: User) -> set[int]:
    managed_ids = {project.id for project in user.projects_owned}
    involved_ids = {
        membership.project_id
        for membership in user.project_memberships
        if membership.project_id not in managed_ids
    }
    involved_ids.update(
        application.role_slot.project_id
        for application in user.applications
        if application.role_slot.project_id not in managed_ids
    )
    return involved_ids


def _admin_user_out(user: User) -> AdminUserOut:
    managed_ids = {project.id for project in user.projects_owned}
    involved_ids = _involved_project_ids(user)
    return AdminUserOut(
        id=user.id,
        username=user.username,
        email=user.email,
        name=user.name,
        major=user.major,
        role=user.role,
        is_guest=user.is_guest,
        is_archived=user.is_archived,
        weekly_hours=user.weekly_hours,
        availability_status=user.availability_status,
        created_at=user.created_at,
        managed_project_count=len(managed_ids),
        involved_project_count=len(involved_ids),
    )


def _admin_user_detail_out(user: User) -> AdminUserDetailOut:
    managed_ids = {project.id for project in user.projects_owned}
    managed_projects = [
        AdminProjectSummary(
            id=project.id,
            title=project.title,
            type=project.type,
            status=project.status,
            role="Owner",
            member_count=len(project.members),
        )
        for project in user.projects_owned
    ]

    involved_by_project: dict[int, AdminProjectSummary] = {}
    for membership in user.project_memberships:
        if membership.project_id in managed_ids:
            continue
        involved_by_project[membership.project_id] = AdminProjectSummary(
            id=membership.project.id,
            title=membership.project.title,
            type=membership.project.type,
            status=membership.project.status,
            role=membership.role_slot.title if membership.role_slot else "Member",
            member_count=len(membership.project.members),
        )
    for application in user.applications:
        slot = application.role_slot
        project = slot.project
        if project.id in managed_ids or project.id in involved_by_project:
            continue
        involved_by_project[project.id] = AdminProjectSummary(
            id=project.id,
            title=project.title,
            type=project.type,
            status=project.status,
            role=f"{slot.title} ({application.status.value})",
            member_count=len(project.members),
        )
    involved_projects = list(involved_by_project.values())
    return AdminUserDetailOut(
        **_admin_user_out(user).model_dump(),
        skills=[SkillOut.model_validate(skill) for skill in user.skills],
        skill_categories=[
            SkillCategoryOut.model_validate(category) for category in user.skill_categories
        ],
        managed_projects=managed_projects,
        involved_projects=involved_projects,
    )


def _active_admin_count(db: Session) -> int:
    return (
        db.scalar(
            select(func.count())
            .select_from(User)
            .where(User.role == UserRole.admin, User.is_archived.is_(False))
        )
        or 0
    )


@router.get("/users", response_model=list[AdminUserOut])
def list_users(
    q: str | None = Query(default=None, max_length=120),
    include_archived: bool = Query(default=False),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[AdminUserOut]:
    statement = select(User).options(
        selectinload(User.projects_owned),
        selectinload(User.project_memberships),
        selectinload(User.applications).joinedload(Application.role_slot),
        selectinload(User.skills),
        selectinload(User.skill_categories),
    )
    if not include_archived:
        statement = statement.where(User.is_archived.is_(False))
    if q:
        pattern = f"%{q}%"
        statement = statement.where(
            or_(
                User.username.ilike(pattern),
                User.email.ilike(pattern),
                User.name.ilike(pattern),
            )
        )
    statement = statement.order_by(func.lower(User.username))
    return [_admin_user_out(user) for user in db.scalars(statement).all()]


@router.get("/users/{user_id}", response_model=AdminUserDetailOut)
def get_user_detail(
    user_id: uuid.UUID,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminUserDetailOut:
    user = db.scalar(
        select(User)
        .where(User.id == user_id)
        .options(
            selectinload(User.projects_owned).selectinload(Project.members),
            selectinload(User.project_memberships)
            .joinedload(ProjectMember.project)
            .selectinload(Project.members),
            selectinload(User.project_memberships).joinedload(ProjectMember.role_slot),
            selectinload(User.applications).joinedload(Application.role_slot),
            selectinload(User.skills),
            selectinload(User.skill_categories),
        )
    )
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return _admin_user_detail_out(user)


@router.post("/admins", response_model=AdminUserOut, status_code=status.HTTP_201_CREATED)
def create_admin(
    payload: AdminCreateRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    existing = db.scalar(
        select(User).where(
            or_(User.email == payload.email, User.username == payload.username)
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already registered",
        )

    admin = User(
        email=payload.email,
        username=payload.username,
        password_hash=hash_password(payload.password, get_settings().bcrypt_rounds),
        name=payload.name,
        major=payload.major,
        role=UserRole.admin,
        is_guest=False,
    )
    db.add(admin)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already registered",
        ) from None
    db.refresh(admin)
    return _admin_user_out(admin)


@router.post("/users/{user_id}/archive", response_model=AdminUserOut)
def archive_user(
    user_id: uuid.UUID,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    user = _get_user_or_404(db, user_id)
    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You cannot archive your own account",
        )
    if user.role == UserRole.admin and _active_admin_count(db) <= 1:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="At least one active admin is required",
        )
    user.is_archived = True
    db.commit()
    db.refresh(user)
    return _admin_user_out(user)


@router.post("/users/{user_id}/restore", response_model=AdminUserOut)
def restore_user(
    user_id: uuid.UUID,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    user = _get_user_or_404(db, user_id)
    user.is_archived = False
    db.commit()
    db.refresh(user)
    return _admin_user_out(user)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: uuid.UUID,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Response:
    user = _get_user_or_404(db, user_id)
    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You cannot delete your own account",
        )
    if user.role == UserRole.admin:
        admin_count = db.scalar(
            select(func.count()).select_from(User).where(User.role == UserRole.admin)
        ) or 0
        if admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="At least one admin account is required",
            )
    db.delete(user)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------------------
# Skill taxonomy
# ---------------------------------------------------------------------------


def _category_name_taken(db: Session, name: str, exclude_id: int | None = None) -> bool:
    statement = select(SkillCategory).where(func.lower(SkillCategory.name) == name.lower())
    if exclude_id is not None:
        statement = statement.where(SkillCategory.id != exclude_id)
    return db.scalar(statement) is not None


@router.post(
    "/skill-categories",
    response_model=SkillCategoryOut,
    status_code=status.HTTP_201_CREATED,
)
def create_skill_category(
    payload: SkillCategoryCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> SkillCategory:
    if _category_name_taken(db, payload.name):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category already exists")
    category = SkillCategory(name=payload.name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/skill-categories/{category_id}", response_model=SkillCategoryOut)
def update_skill_category(
    category_id: int,
    payload: SkillCategoryUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> SkillCategory:
    category = db.get(SkillCategory, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    if _category_name_taken(db, payload.name, exclude_id=category.id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category already exists")
    category.name = payload.name
    db.commit()
    db.refresh(category)
    return category


@router.delete("/skill-categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill_category(
    category_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Response:
    category = db.get(SkillCategory, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    if category.skills:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Move or delete the subskills in this category first",
        )
    db.delete(category)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/skills", response_model=SkillOut, status_code=status.HTTP_201_CREATED)
def create_admin_skill(
    payload: AdminSkillCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Skill:
    category = db.get(SkillCategory, payload.category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    existing = db.scalar(select(Skill).where(func.lower(Skill.name) == payload.name.lower()))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Skill already exists")
    skill = Skill(name=payload.name, category_id=category.id, is_custom=False)
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return skill


@router.put("/skills/{skill_id}", response_model=SkillOut)
def update_admin_skill(
    skill_id: int,
    payload: AdminSkillUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Skill:
    skill = db.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")

    if payload.category_id is not None:
        category = db.get(SkillCategory, payload.category_id)
        if category is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        skill.category_id = category.id

    if payload.name is not None:
        existing = db.scalar(
            select(Skill).where(
                func.lower(Skill.name) == payload.name.lower(), Skill.id != skill.id
            )
        )
        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Skill already exists")
        skill.name = payload.name

    db.commit()
    db.refresh(skill)
    return skill


@router.delete("/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_admin_skill(
    skill_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Response:
    skill = db.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")
    db.delete(skill)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
