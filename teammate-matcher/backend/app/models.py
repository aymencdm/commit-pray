"""SQLAlchemy models. User IDs are UUIDs; other primary keys are decimal integers."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base
from .enums import (
    ApplicationStatus,
    AvailabilityStatus,
    ProjectStatus,
    ProjectType,
    RoleCategory,
    SlotStatus,
    UserRole,
)


def _enum_column(enum_cls, name: str) -> SAEnum:
    return SAEnum(
        enum_cls,
        native_enum=False,
        validate_strings=True,
        values_callable=lambda members: [member.value for member in members],
        name=name,
    )


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(
        String(30, collation="NOCASE"), unique=True, index=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        _enum_column(UserRole, "user_role"), default=UserRole.student, nullable=False
    )
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    major: Mapped[str | None] = mapped_column(String(120))
    avatar_url: Mapped[str | None] = mapped_column(String(2048))
    availability_status: Mapped[AvailabilityStatus] = mapped_column(
        _enum_column(AvailabilityStatus, "availability_status"),
        default=AvailabilityStatus.looking_for_team,
        nullable=False,
    )
    weekly_hours: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    motivations: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    portfolio_url: Mapped[str | None] = mapped_column(String(2048))
    github_url: Mapped[str | None] = mapped_column(String(2048))
    is_guest: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    skills: Mapped[list["Skill"]] = relationship(
        secondary="user_skills",
        back_populates="users",
        lazy="selectin",
    )
    skill_categories: Mapped[list["SkillCategory"]] = relationship(
        secondary="user_skill_categories",
        lazy="selectin",
    )
    projects_owned: Mapped[list["Project"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    applications: Mapped[list["Application"]] = relationship(
        back_populates="applicant",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    project_memberships: Mapped[list["ProjectMember"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    __table_args__ = (
        CheckConstraint("weekly_hours >= 0 AND weekly_hours <= 168", name="ck_users_weekly_hours"),
    )


class SkillCategory(Base):
    __tablename__ = "skill_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(
        String(60, collation="NOCASE"), unique=True, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    skills: Mapped[list["Skill"]] = relationship(
        back_populates="category", order_by="Skill.name", lazy="selectin"
    )


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("skill_categories.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(
        String(40, collation="NOCASE"), unique=True, nullable=False
    )
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    category: Mapped[SkillCategory] = relationship(back_populates="skills", lazy="joined")
    users: Mapped[list[User]] = relationship(secondary="user_skills", back_populates="skills")


class UserSkill(Base):
    __tablename__ = "user_skills"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )


class UserSkillCategory(Base):
    __tablename__ = "user_skill_categories"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("skill_categories.id", ondelete="CASCADE"), primary_key=True
    )


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[ProjectType] = mapped_column(_enum_column(ProjectType, "project_type"), nullable=False)
    max_members: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[ProjectStatus] = mapped_column(
        _enum_column(ProjectStatus, "project_status"),
        default=ProjectStatus.active,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    owner: Mapped[User] = relationship(back_populates="projects_owned", lazy="joined")
    members: Mapped[list["ProjectMember"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    role_slots: Mapped[list["RoleSlot"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="RoleSlot.created_at"
    )

    __table_args__ = (
        CheckConstraint("max_members >= 2 AND max_members <= 12", name="ck_projects_max_members"),
    )


class ProjectMember(Base):
    __tablename__ = "project_members"

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    role_slot_id: Mapped[int | None] = mapped_column(
        ForeignKey("role_slots.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    project: Mapped[Project] = relationship(back_populates="members")
    user: Mapped[User] = relationship(back_populates="project_memberships", lazy="joined")
    role_slot: Mapped["RoleSlot | None"] = relationship(lazy="joined")


class RoleSlot(Base):
    __tablename__ = "role_slots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[RoleCategory] = mapped_column(
        _enum_column(RoleCategory, "role_category"), nullable=False
    )
    hrs_per_week: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[SlotStatus] = mapped_column(
        _enum_column(SlotStatus, "slot_status"), default=SlotStatus.open, nullable=False
    )
    filled_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    project: Mapped[Project] = relationship(back_populates="role_slots")
    skills: Mapped[list[Skill]] = relationship(
        secondary="role_slot_skills", lazy="selectin"
    )
    applications: Mapped[list["Application"]] = relationship(
        back_populates="role_slot", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint("hrs_per_week >= 1 AND hrs_per_week <= 40", name="ck_role_slots_hours"),
    )


class RoleSlotSkill(Base):
    __tablename__ = "role_slot_skills"

    role_slot_id: Mapped[int] = mapped_column(
        ForeignKey("role_slots.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_slot_id: Mapped[int] = mapped_column(
        ForeignKey("role_slots.id", ondelete="CASCADE"), index=True, nullable=False
    )
    applicant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    pitch: Mapped[str] = mapped_column(String(500), nullable=False)
    link: Mapped[str | None] = mapped_column(String(2048))
    status: Mapped[ApplicationStatus] = mapped_column(
        _enum_column(ApplicationStatus, "application_status"),
        default=ApplicationStatus.pending,
        nullable=False,
    )
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    breakdown: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    role_slot: Mapped[RoleSlot] = relationship(back_populates="applications")
    applicant: Mapped[User] = relationship(back_populates="applications", lazy="joined")

    __table_args__ = (
        UniqueConstraint("role_slot_id", "applicant_id", name="uq_applications_slot_applicant"),
        CheckConstraint("score >= 0 AND score <= 100", name="ck_applications_score"),
    )
