"""Shared enumerations used by models and schemas."""

from enum import Enum


class ProjectType(str, Enum):
    hackathon = "hackathon"
    class_project = "class_project"
    startup = "startup"
    research = "research"


class AvailabilityStatus(str, Enum):
    looking_for_team = "looking_for_team"
    open_to_offers = "open_to_offers"
    not_available = "not_available"


class UserRole(str, Enum):
    student = "student"
    admin = "admin"


class RoleCategory(str, Enum):
    backend = "backend"
    frontend = "frontend"
    fullstack = "fullstack"
    mobile = "mobile"
    ui_ux_design = "ui_ux_design"
    data_science = "data_science"
    ml_ai = "ml_ai"
    embedded_electronics = "embedded_electronics"
    robotics_hardware = "robotics_hardware"
    qa_testing = "qa_testing"
    product_management = "product_management"
    business_marketing = "business_marketing"
    writing_content = "writing_content"
    other = "other"


class ProjectStatus(str, Enum):
    active = "active"
    full = "full"
    closed = "closed"


class SlotStatus(str, Enum):
    open = "open"
    filled = "filled"
    closed = "closed"


class ApplicationStatus(str, Enum):
    pending = "pending"
    accepted = "accepted"
    declined = "declined"
    withdrawn = "withdrawn"
