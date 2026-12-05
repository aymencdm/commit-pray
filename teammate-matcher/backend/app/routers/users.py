"""Profile and skill-set endpoints for the current user, plus public profiles."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Skill, SkillCategory, User
from ..schemas import (
    PublicUserOut,
    UserOut,
    UserSkillCategoriesUpdate,
    UserSkillsUpdate,
    UserUpdate,
)
from ..security import get_current_user, get_db

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.put("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    data = payload.model_dump(exclude_unset=True)

    for url_field in ("portfolio_url", "github_url"):
        if url_field in data and data[url_field] is not None:
            data[url_field] = str(data[url_field])

    if "motivations" in data:
        data["motivations"] = [motivation.value for motivation in data["motivations"]]

    for field_name, value in data.items():
        setattr(current_user, field_name, value)

    db.commit()
    db.refresh(current_user)
    return current_user


@router.put("/me/skills", response_model=UserOut)
def replace_my_skills(
    payload: UserSkillsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    requested_ids = payload.skill_ids
    if requested_ids:
        skills = list(db.scalars(select(Skill).where(Skill.id.in_(requested_ids))).all())
    else:
        skills = []

    found_ids = {skill.id for skill in skills}
    missing = [str(skill_id) for skill_id in requested_ids if skill_id not in found_ids]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": "Unknown skill ids", "missing": missing},
        )

    current_user.skills = skills
    db.commit()
    db.refresh(current_user)
    return current_user


@router.put("/me/skill-categories", response_model=UserOut)
def replace_my_skill_categories(
    payload: UserSkillCategoriesUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    requested_ids = payload.category_ids
    if requested_ids:
        categories = list(
            db.scalars(select(SkillCategory).where(SkillCategory.id.in_(requested_ids))).all()
        )
    else:
        categories = []

    found_ids = {category.id for category in categories}
    missing = [str(category_id) for category_id in requested_ids if category_id not in found_ids]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": "Unknown skill category ids", "missing": missing},
        )

    current_user.skill_categories = categories
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/{user_id}", response_model=PublicUserOut)
def get_public_user(
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
