"""Skill catalogue endpoints."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Skill, User
from ..schemas import SkillCreate, SkillOut
from ..security import get_current_user, get_db

router = APIRouter(prefix="/skills", tags=["skills"])


@router.get("", response_model=list[SkillOut])
def list_skills(
    q: str | None = Query(default=None, max_length=40),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[Skill]:
    statement = select(Skill).order_by(func.lower(Skill.name))
    if q:
        statement = statement.where(Skill.name.ilike(f"%{q}%"))
    return list(db.scalars(statement.limit(100)).all())


@router.post("", response_model=SkillOut)
def create_skill(
    payload: SkillCreate,
    response: Response,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> Skill:
    existing = db.scalar(select(Skill).where(func.lower(Skill.name) == payload.name.lower()))
    if existing is not None:
        response.status_code = status.HTTP_200_OK
        return existing

    skill = Skill(name=payload.name, is_custom=True)
    db.add(skill)
    try:
        db.commit()
    except IntegrityError:
        # A concurrent request inserted the same name first.
        db.rollback()
        existing = db.scalar(select(Skill).where(func.lower(Skill.name) == payload.name.lower()))
        if existing is None:
            raise
        response.status_code = status.HTTP_200_OK
        return existing

    db.refresh(skill)
    response.status_code = status.HTTP_201_CREATED
    return skill
