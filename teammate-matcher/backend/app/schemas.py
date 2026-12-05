"""Pydantic schemas: separate Create / Update / Out shapes, extra fields forbidden."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl, field_validator, model_validator

from .enums import (
    ApplicationStatus,
    AvailabilityStatus,
    ProjectStatus,
    ProjectType,
    RoleCategory,
    SlotStatus,
    UserRole,
)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


def _normalize_email(value: str) -> str:
    return value.strip().lower()


def _check_password_bytes(value: str) -> str:
    # bcrypt only uses the first 72 bytes; reject longer input instead of
    # silently truncating it.
    if len(value.encode("utf-8")) > 72:
        raise ValueError("Password must be at most 72 bytes")
    return value


class SignupRequest(StrictModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(min_length=1, max_length=100)
    major: str | None = Field(default=None, max_length=120)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return _normalize_email(value)

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("password")
    @classmethod
    def password_bytes(cls, value: str) -> str:
        return _check_password_bytes(value)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank")
        return value


class LoginRequest(StrictModel):
    # `identifier` accepts either an email or a username. `email` is kept as a
    # backwards-compatible alias for existing clients.
    identifier: str | None = Field(default=None, min_length=1, max_length=255)
    email: str | None = Field(default=None, min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=128)

    @model_validator(mode="after")
    def require_exactly_one_identifier(self) -> "LoginRequest":
        if bool(self.identifier) == bool(self.email):
            raise ValueError("Provide exactly one of identifier or email")
        return self

    @property
    def login_identifier(self) -> str:
        return (self.identifier or self.email or "").strip().lower()

    @field_validator("password")
    @classmethod
    def password_bytes(cls, value: str) -> str:
        return _check_password_bytes(value)


class SkillOut(ORMModel):
    id: int
    category_id: int
    name: str
    is_custom: bool


class SkillCategoryOut(ORMModel):
    id: int
    name: str
    skills: list[SkillOut] = Field(default_factory=list)


class SkillCreate(StrictModel):
    name: str = Field(min_length=1, max_length=40)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Skill name cannot be blank")
        return value


class UserOut(ORMModel):
    id: uuid.UUID
    email: EmailStr
    username: str
    role: UserRole
    is_archived: bool
    name: str
    major: str | None
    avatar_url: str | None
    availability_status: AvailabilityStatus
    weekly_hours: int
    motivations: list[ProjectType]
    portfolio_url: str | None
    github_url: str | None
    is_guest: bool
    created_at: datetime
    skills: list[SkillOut] = Field(default_factory=list)
    skill_categories: list[SkillCategoryOut] = Field(default_factory=list)


class PublicUserOut(ORMModel):
    """Public profile: deliberately excludes email and password_hash."""

    id: uuid.UUID
    username: str
    name: str
    major: str | None
    avatar_url: str | None
    availability_status: AvailabilityStatus
    weekly_hours: int
    motivations: list[ProjectType]
    portfolio_url: str | None
    github_url: str | None
    created_at: datetime
    skills: list[SkillOut] = Field(default_factory=list)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserUpdate(StrictModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    major: str | None = Field(default=None, max_length=120)
    availability_status: AvailabilityStatus | None = None
    weekly_hours: int | None = Field(default=None, ge=0, le=168)
    motivations: list[ProjectType] | None = Field(default=None, max_length=4)
    portfolio_url: HttpUrl | None = None
    github_url: HttpUrl | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank")
        return value

    @field_validator("motivations")
    @classmethod
    def dedupe_motivations(cls, value: list[ProjectType] | None) -> list[ProjectType] | None:
        if value is None:
            return None
        return list(dict.fromkeys(value))

    @model_validator(mode="after")
    def reject_nulls_for_required_fields(self) -> "UserUpdate":
        for field_name in ("name", "availability_status", "weekly_hours", "motivations"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class UserSkillsUpdate(StrictModel):
    skill_ids: list[int] = Field(default_factory=list, max_length=100)

    @field_validator("skill_ids")
    @classmethod
    def dedupe_ids(cls, value: list[int]) -> list[int]:
        return list(dict.fromkeys(value))


class UserSkillCategoriesUpdate(StrictModel):
    category_ids: list[int] = Field(default_factory=list, max_length=100)

    @field_validator("category_ids")
    @classmethod
    def dedupe_ids(cls, value: list[int]) -> list[int]:
        return list(dict.fromkeys(value))


# ---------------------------------------------------------------------------
# Projects, role slots, matching
# ---------------------------------------------------------------------------


class MatchBreakdown(BaseModel):
    score: int
    skills_matched: list[str]
    skills_missing: list[str]
    availability_ok: bool
    hours_needed: int
    hours_available: int
    motivation_ok: bool
    explanation: str


class RoleSlotCreate(StrictModel):
    title: str = Field(min_length=1, max_length=100)
    category: RoleCategory
    skill_ids: list[int] = Field(default_factory=list, max_length=20)
    hrs_per_week: int = Field(ge=1, le=40)

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Role title cannot be blank")
        return value

    @field_validator("skill_ids")
    @classmethod
    def dedupe_skill_ids(cls, value: list[int]) -> list[int]:
        return list(dict.fromkeys(value))


class RoleSlotUpdate(StrictModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    category: RoleCategory | None = None
    skill_ids: list[int] | None = Field(default=None, max_length=20)
    hrs_per_week: int | None = Field(default=None, ge=1, le=40)
    status: SlotStatus | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Role title cannot be blank")
        return value

    @field_validator("skill_ids")
    @classmethod
    def dedupe_skill_ids(cls, value: list[int] | None) -> list[int] | None:
        if value is None:
            return None
        return list(dict.fromkeys(value))

    @field_validator("status")
    @classmethod
    def only_open_or_closed(cls, value: SlotStatus | None) -> SlotStatus | None:
        if value == SlotStatus.filled:
            raise ValueError("Use the accept flow to fill a role slot")
        return value


class RoleSlotOut(ORMModel):
    id: int
    title: str
    category: RoleCategory
    hrs_per_week: int
    status: SlotStatus
    filled_by_user_id: uuid.UUID | None
    created_at: datetime
    skills: list[SkillOut] = Field(default_factory=list)
    # Filled by the detail/recommended endpoints, not stored on the row.
    my_match: MatchBreakdown | None = None
    my_application_status: ApplicationStatus | None = None


class TeamMemberOut(BaseModel):
    user_id: uuid.UUID
    name: str
    major: str | None
    role_slot_id: int | None
    role_title: str | None


class BestMatchOut(BaseModel):
    role_slot_id: int
    role_title: str
    score: int


class ProjectCardOut(BaseModel):
    id: int
    title: str
    description: str
    type: ProjectType
    status: ProjectStatus
    max_members: int
    member_count: int
    open_role_count: int
    open_roles: list[str]
    skills: list[str]
    best_match: BestMatchOut | None
    created_at: datetime


class ProjectDetailOut(BaseModel):
    id: int
    title: str
    description: str
    type: ProjectType
    status: ProjectStatus
    max_members: int
    member_count: int
    created_at: datetime
    owner: PublicUserOut
    members: list[TeamMemberOut]
    role_slots: list[RoleSlotOut]
    missing_categories: list[RoleCategory]
    missing_skills: list[str]
    is_owner: bool


class ProjectCreate(StrictModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=5000)
    type: ProjectType
    max_members: int = Field(ge=2, le=12)
    role_slots: list[RoleSlotCreate] = Field(min_length=1, max_length=11)

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Project title cannot be blank")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Description cannot be blank")
        return value

    @model_validator(mode="after")
    def slots_fit_in_team(self) -> "ProjectCreate":
        if len(self.role_slots) + 1 > self.max_members:
            raise ValueError("Role slots plus the owner must not exceed max_members")
        return self


class ProjectUpdate(StrictModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, min_length=1, max_length=5000)
    type: ProjectType | None = None
    max_members: int | None = Field(default=None, ge=2, le=12)
    status: ProjectStatus | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Project title cannot be blank")
        return value

    @field_validator("status")
    @classmethod
    def only_active_or_closed(cls, value: ProjectStatus | None) -> ProjectStatus | None:
        if value == ProjectStatus.full:
            raise ValueError("The full status is derived from open slots and team size")
        return value


class RecommendedSlotOut(BaseModel):
    project_id: int
    project_title: str
    project_type: ProjectType
    role_slot_id: int
    role_title: str
    category: RoleCategory
    hrs_per_week: int
    skills: list[SkillOut]
    match: MatchBreakdown


# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------


class ApplicationCreate(StrictModel):
    pitch: str = Field(min_length=10, max_length=500)
    link: HttpUrl | None = None

    @field_validator("pitch")
    @classmethod
    def strip_pitch(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 10:
            raise ValueError("Pitch must be at least 10 characters")
        return value


class ApplicationOut(BaseModel):
    id: int
    role_slot_id: int
    role_title: str
    project_id: int
    project_title: str
    applicant_id: uuid.UUID
    pitch: str
    link: str | None
    status: ApplicationStatus
    score: int
    breakdown: MatchBreakdown
    created_at: datetime


class IncomingApplicationOut(ApplicationOut):
    applicant: PublicUserOut


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------


class AdminCreateRequest(SignupRequest):
    pass


class AdminProjectSummary(BaseModel):
    id: int
    title: str
    type: ProjectType
    status: ProjectStatus
    role: str
    member_count: int


class AdminUserOut(BaseModel):
    id: uuid.UUID
    username: str
    email: EmailStr
    name: str
    major: str | None
    role: UserRole
    is_guest: bool
    is_archived: bool
    weekly_hours: int
    availability_status: AvailabilityStatus
    created_at: datetime
    managed_project_count: int
    involved_project_count: int


class AdminUserDetailOut(AdminUserOut):
    skills: list[SkillOut]
    skill_categories: list[SkillCategoryOut]
    managed_projects: list[AdminProjectSummary]
    involved_projects: list[AdminProjectSummary]


class SkillCategoryCreate(StrictModel):
    name: str = Field(min_length=1, max_length=60)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Category name cannot be blank")
        return value


class SkillCategoryUpdate(StrictModel):
    name: str = Field(min_length=1, max_length=60)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Category name cannot be blank")
        return value


class AdminSkillCreate(StrictModel):
    name: str = Field(min_length=1, max_length=40)
    category_id: int

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Skill name cannot be blank")
        return value


class AdminSkillUpdate(StrictModel):
    name: str | None = Field(default=None, min_length=1, max_length=40)
    category_id: int | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = " ".join(value.split())
        if not value:
            raise ValueError("Skill name cannot be blank")
        return value

