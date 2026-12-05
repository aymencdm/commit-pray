"""Pydantic schemas: separate Create / Update / Out shapes, extra fields forbidden."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl, field_validator, model_validator

from .enums import AvailabilityStatus, ProjectType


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
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(min_length=1, max_length=100)
    major: str | None = Field(default=None, max_length=120)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return _normalize_email(value)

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
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return _normalize_email(value)

    @field_validator("password")
    @classmethod
    def password_bytes(cls, value: str) -> str:
        return _check_password_bytes(value)


class SkillOut(ORMModel):
    id: uuid.UUID
    name: str
    is_custom: bool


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


class PublicUserOut(ORMModel):
    """Public profile: deliberately excludes email and password_hash."""

    id: uuid.UUID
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
    skill_ids: list[uuid.UUID] = Field(default_factory=list, max_length=100)

    @field_validator("skill_ids")
    @classmethod
    def dedupe_ids(cls, value: list[uuid.UUID]) -> list[uuid.UUID]:
        return list(dict.fromkeys(value))
