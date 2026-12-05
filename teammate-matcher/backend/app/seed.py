"""Seed demo data.

Usage:
    python -m app.seed [--reset] [--if-empty]

The database is only seeded when it is empty unless --reset is passed.
"""

import argparse
import uuid

from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .config import Settings, get_settings
from .db import Base, create_engine_and_session
from .enums import (
    ApplicationStatus,
    AvailabilityStatus,
    ProjectStatus,
    ProjectType,
    RoleCategory,
    SlotStatus,
    UserRole,
)
from .matching import user_effective_skills
from .models import (
    Application,
    Project,
    ProjectMember,
    RoleSlot,
    Skill,
    SkillCategory,
    User,
)
from .security import hash_password

GUEST_EMAIL = "demo@otc.dev"
GUEST_PASSWORD = "demo1234"


def _uid(number: int) -> uuid.UUID:
    """Deterministic v4-formatted UUIDs for user accounts (stable across resets)."""
    return uuid.UUID(f"{number:08d}-0000-4000-8000-{number:012d}")


DEMO_USER_ID = _uid(1)

SKILL_CATEGORIES = [
    ("Programming Languages", ["Python", "JavaScript", "TypeScript", "SQL"]),
    ("Frontend", ["React"]),
    ("Backend", ["Node.js", "FastAPI", "PostgreSQL"]),
    ("Data & AI", ["Machine Learning", "PyTorch", "Data Analysis"]),
    ("Design", ["Figma", "UI/UX Design"]),
    ("Mobile", ["Flutter", "Swift", "Kotlin"]),
    ("Tools & DevOps", ["Docker", "Git"]),
    ("Product & Writing", ["Product Management", "Technical Writing"]),
    ("Other", []),
]

USERS = [
    {
        "key": "demo",
        "id": _uid(1),
        "email": GUEST_EMAIL,
        "username": "demo",
        "name": "Demo Student",
        "major": "Computer Science",
        "is_guest": True,
        "hours": 0,
        "motivations": [],
        "skills": [],
        "status": AvailabilityStatus.looking_for_team,
    },
    {
        "key": "lead",
        "id": _uid(2),
        "email": "lead@otc.dev",
        "username": "aisha",
        "categories": ["Product & Writing"],
        "name": "Aisha Rahman",
        "major": "Software Engineering",
        "is_guest": False,
        "hours": 15,
        "motivations": ["hackathon", "startup"],
        "skills": ["Python", "React", "SQL", "Docker", "Product Management"],
        "status": AvailabilityStatus.looking_for_team,
    },
    {
        "key": "student1",
        "id": _uid(3),
        "email": "omar@otc.dev",
        "username": "omar",
        "categories": ["Data & AI"],
        "name": "Omar Haddad",
        "major": "Computer Science",
        "is_guest": False,
        "hours": 20,
        "motivations": ["hackathon", "research", "class_project"],
        "skills": ["Python", "SQL", "Machine Learning", "PyTorch"],
        "status": AvailabilityStatus.looking_for_team,
    },
    {
        "key": "student2",
        "id": _uid(4),
        "email": "lina@otc.dev",
        "username": "lina",
        "categories": ["Design", "Frontend"],
        "name": "Lina Farah",
        "major": "Software Engineering",
        "is_guest": False,
        "hours": 12,
        "motivations": ["startup", "class_project"],
        "skills": ["React", "Node.js", "TypeScript", "Git", "Figma", "UI/UX Design"],
        "status": AvailabilityStatus.open_to_offers,
    },
    {
        "key": "student3",
        "id": _uid(5),
        "email": "youssef@otc.dev",
        "username": "youssef",
        "categories": ["Data & AI"],
        "name": "Youssef Mansour",
        "major": "Data Science",
        "is_guest": False,
        "hours": 18,
        "motivations": ["research", "class_project"],
        "skills": ["Python", "Data Analysis", "SQL", "Machine Learning", "PyTorch"],
        "status": AvailabilityStatus.looking_for_team,
    },
    {
        "key": "student4",
        "id": _uid(6),
        "email": "sara@otc.dev",
        "username": "sara",
        "categories": ["Design"],
        "name": "Sara Khoury",
        "major": "Interaction Design",
        "is_guest": False,
        "hours": 10,
        "motivations": ["startup", "hackathon"],
        "skills": ["Figma", "UI/UX Design", "Technical Writing", "React"],
        "status": AvailabilityStatus.open_to_offers,
    },
    {
        "key": "student5",
        "id": _uid(7),
        "email": "mehdi@otc.dev",
        "username": "mehdi",
        "categories": ["Frontend"],
        "name": "Mehdi Nasser",
        "major": "Computer Science",
        "is_guest": False,
        "hours": 8,
        "motivations": ["hackathon", "startup"],
        "skills": ["JavaScript", "React", "Node.js"],
        "status": AvailabilityStatus.looking_for_team,
    },
    {
        "key": "student6",
        "id": _uid(8),
        "email": "nour@otc.dev",
        "username": "nour",
        "categories": ["Backend", "Tools & DevOps"],
        "name": "Nour Saab",
        "major": "Computer Engineering",
        "is_guest": False,
        "hours": 14,
        "motivations": ["research", "hackathon"],
        "skills": ["Python", "Docker", "Git"],
        "status": AvailabilityStatus.not_available,
    },
    {
        "key": "student7",
        "id": _uid(9),
        "email": "karim@otc.dev",
        "username": "karim",
        "categories": ["Mobile"],
        "name": "Karim Aziz",
        "major": "Mobile Computing",
        "is_guest": False,
        "hours": 16,
        "motivations": ["startup", "class_project"],
        "skills": ["Flutter", "Kotlin", "Swift"],
        "status": AvailabilityStatus.looking_for_team,
    },
    {
        "key": "student8",
        "id": _uid(10),
        "email": "rania@otc.dev",
        "username": "rania",
        "categories": ["Backend", "Product & Writing"],
        "name": "Rania Sleiman",
        "major": "Information Systems",
        "is_guest": False,
        "hours": 9,
        "motivations": ["class_project", "startup"],
        "skills": ["SQL", "PostgreSQL", "Python", "FastAPI", "Product Management", "Git"],
        "status": AvailabilityStatus.open_to_offers,
    },
    {
        "key": "admin",
        "id": _uid(11),
        "email": "admin@otc.dev",
        "username": "admin",
        "password": "admin1234",
        "role": UserRole.admin,
        "name": "System Admin",
        "major": "Administration",
        "is_guest": False,
        "hours": 0,
        "motivations": [],
        "skills": [],
        "categories": [],
        "status": AvailabilityStatus.looking_for_team,
    },
]

PROJECTS = [
    {
        "key": "p1",
        "id": 201,
        "owner": "lead",
        "title": "Campus Ride Share",
        "type": ProjectType.startup,
        "max_members": 5,
        "description": "A trusted ride-sharing board for students commuting between campus and the city. We need a small team to launch a pilot this semester.",
        "slots": [
            {"title": "Backend Developer", "category": RoleCategory.backend, "hours": 10, "skills": ["Python", "SQL"]},
            {"title": "UI/UX Designer", "category": RoleCategory.ui_ux_design, "hours": 6, "skills": ["Figma", "UI/UX Design"]},
            {"title": "Mobile Developer", "category": RoleCategory.mobile, "hours": 8, "skills": ["Flutter"]},
        ],
    },
    {
        "key": "p2",
        "id": 202,
        "owner": "student1",
        "title": "AI Study Buddy",
        "type": ProjectType.hackathon,
        "max_members": 4,
        "description": "A 36-hour hackathon build: an assistant that turns lecture notes into practice questions. Looking for an ML builder and a frontend developer.",
        "slots": [
            {"title": "ML Engineer", "category": RoleCategory.ml_ai, "hours": 12, "skills": ["Python", "PyTorch", "Machine Learning"]},
            {"title": "Frontend Developer", "category": RoleCategory.frontend, "hours": 8, "skills": ["React", "TypeScript"]},
        ],
    },
    {
        "key": "p3",
        "id": 203,
        "owner": "student2",
        "title": "Course Planner",
        "type": ProjectType.class_project,
        "max_members": 4,
        "description": "A class project to help students plan prerequisite chains across semesters. React frontend with a small Node API.",
        "slots": [
            {"title": "Fullstack Developer", "category": RoleCategory.fullstack, "hours": 10, "skills": ["React", "Node.js"]},
            {"title": "QA Tester", "category": RoleCategory.qa_testing, "hours": 4, "skills": ["Git"]},
        ],
    },
    {
        "key": "p4",
        "id": 204,
        "owner": "student3",
        "title": "Robotics Line Follower",
        "type": ProjectType.research,
        "max_members": 4,
        "description": "Research prototype for a competition line-following robot. We need embedded software and hardware help.",
        "slots": [
            {"title": "Embedded Developer", "category": RoleCategory.embedded_electronics, "hours": 10, "skills": ["Python"]},
            {"title": "Hardware Builder", "category": RoleCategory.robotics_hardware, "hours": 6, "skills": ["Git"]},
        ],
    },
    {
        "key": "p5",
        "id": 205,
        "owner": "student4",
        "title": "Startup Landing Page",
        "type": ProjectType.startup,
        "max_members": 3,
        "description": "A polished landing page and waitlist for a student startup. Fast turnaround, design-heavy work.",
        "slots": [
            {"title": "Frontend Developer", "category": RoleCategory.frontend, "hours": 6, "skills": ["React", "JavaScript"]},
            {"title": "Visual Designer", "category": RoleCategory.ui_ux_design, "hours": 4, "skills": ["Figma"]},
        ],
    },
    {
        "key": "p6",
        "id": 206,
        "owner": "student5",
        "title": "Data Viz Dashboard",
        "type": ProjectType.class_project,
        "max_members": 4,
        "description": "Turn open campus data into an interactive dashboard for a data visualization class.",
        "slots": [
            {"title": "Data Analyst", "category": RoleCategory.data_science, "hours": 8, "skills": ["Python", "Data Analysis", "SQL"]},
            {"title": "Frontend Developer", "category": RoleCategory.frontend, "hours": 6, "skills": ["React", "TypeScript"]},
        ],
    },
    {
        "key": "p7",
        "id": 207,
        "owner": "student6",
        "title": "Hackathon Health Tracker",
        "type": ProjectType.hackathon,
        "max_members": 4,
        "description": "A mobile-first habit and health tracker for a weekend hackathon. Small scope, strong demo.",
        "slots": [
            {"title": "Mobile Developer", "category": RoleCategory.mobile, "hours": 10, "skills": ["Flutter", "Kotlin"]},
            {"title": "Backend Developer", "category": RoleCategory.backend, "hours": 8, "skills": ["FastAPI", "PostgreSQL"]},
        ],
    },
    {
        "key": "p8",
        "id": 208,
        "owner": "student7",
        "title": "Research Paper Assistant",
        "type": ProjectType.research,
        "max_members": 3,
        "description": "A research tool that summarizes papers and extracts citations. Looking for ML and technical writing support.",
        "slots": [
            {"title": "ML Researcher", "category": RoleCategory.ml_ai, "hours": 10, "skills": ["PyTorch", "Machine Learning"]},
            {"title": "Technical Writer", "category": RoleCategory.writing_content, "hours": 5, "skills": ["Technical Writing"]},
        ],
    },
    {
        "key": "p9",
        "id": 209,
        "owner": "student8",
        "title": "Campus Marketplace",
        "type": ProjectType.startup,
        "max_members": 5,
        "description": "Buy and sell textbooks and dorm supplies inside a verified campus network.",
        "slots": [
            {"title": "Fullstack Developer", "category": RoleCategory.fullstack, "hours": 12, "skills": ["Node.js", "React", "PostgreSQL"]},
            {"title": "Product Manager", "category": RoleCategory.product_management, "hours": 5, "skills": ["Product Management"]},
        ],
    },
    {
        "key": "p10",
        "id": 210,
        "owner": "student5",
        "title": "Smart Attendance",
        "type": ProjectType.class_project,
        "max_members": 4,
        "description": "A QR-based attendance tool for small classes, with a teacher dashboard.",
        "slots": [
            {"title": "Backend Developer", "category": RoleCategory.backend, "hours": 8, "skills": ["Python", "FastAPI"]},
            {"title": "Mobile Developer", "category": RoleCategory.mobile, "hours": 8, "skills": ["Flutter"]},
        ],
    },
    {
        "key": "p11",
        "id": 211,
        "owner": "student8",
        "title": "Open Source Doc Bot",
        "type": ProjectType.research,
        "max_members": 3,
        "description": "A documentation assistant for student open-source projects. Researching retrieval quality and writing the docs.",
        "slots": [
            {"title": "Backend Developer", "category": RoleCategory.backend, "hours": 8, "skills": ["Python", "FastAPI"]},
            {"title": "Technical Writer", "category": RoleCategory.writing_content, "hours": 6, "skills": ["Technical Writing"]},
        ],
    },
    {
        "key": "p12",
        "id": 212,
        "owner": "lead",
        "title": "Esports Tournament App",
        "type": ProjectType.hackathon,
        "max_members": 3,
        "description": "Brackets, check-ins, and live scores for a campus esports night.",
        "slots": [
            {"title": "Frontend Developer", "category": RoleCategory.frontend, "hours": 8, "skills": ["React", "TypeScript"]},
            {"title": "Backend Developer", "category": RoleCategory.backend, "hours": 8, "skills": ["Node.js", "SQL"]},
        ],
    },
    {
        "key": "p13",
        "id": 213,
        "owner": "student2",
        "title": "Sustainability Tracker",
        "type": ProjectType.startup,
        "max_members": 4,
        "description": "Help students track commuting and recycling habits with simple weekly goals.",
        "slots": [
            {"title": "Data Analyst", "category": RoleCategory.data_science, "hours": 8, "skills": ["Python", "Data Analysis"]},
            {"title": "UI/UX Designer", "category": RoleCategory.ui_ux_design, "hours": 6, "skills": ["Figma", "UI/UX Design"]},
        ],
    },
    {
        "key": "p14",
        "id": 214,
        "owner": "student3",
        "title": "Voice Notes App",
        "type": ProjectType.class_project,
        "max_members": 3,
        "description": "Record, transcribe, and tag voice notes for students. Both role slots are filled.",
        "slots": [
            {"title": "Mobile Developer", "category": RoleCategory.mobile, "hours": 10, "skills": ["Swift", "Kotlin"]},
            {"title": "Backend Developer", "category": RoleCategory.backend, "hours": 8, "skills": ["Python", "SQL"]},
        ],
    },
    {
        "key": "p15",
        "id": 215,
        "owner": "student4",
        "title": "Archived Weather Project",
        "type": ProjectType.research,
        "max_members": 3,
        "description": "An old weather-data project kept for reference. No longer recruiting.",
        "status": ProjectStatus.closed,
        "slots": [
            {"title": "Data Analyst", "category": RoleCategory.data_science, "hours": 6, "skills": ["Python"], "status": SlotStatus.closed},
            {"title": "Technical Writer", "category": RoleCategory.writing_content, "hours": 4, "skills": ["Technical Writing"], "status": SlotStatus.closed},
        ],
    },
]

APPLICATIONS = [
    {
        "id": 501,
        "project": "p1",
        "slot": 0,
        "applicant": "student1",
        "status": ApplicationStatus.pending,
        "pitch": "I build FastAPI backends and have shipped two class projects with PostgreSQL.",
        "link": "https://github.com/omarhaddad",
    },
    {
        "id": 502,
        "project": "p1",
        "slot": 1,
        "applicant": "student2",
        "status": ApplicationStatus.pending,
        "pitch": "I can own the design system and run quick usability tests with students.",
        "link": None,
    },
    {
        "id": 503,
        "project": "p2",
        "slot": 0,
        "applicant": "student3",
        "status": ApplicationStatus.pending,
        "pitch": "I have trained small language models with PyTorch and can own the ML pipeline.",
        "link": None,
    },
    {
        "id": 504,
        "project": "p3",
        "slot": 0,
        "applicant": "student4",
        "status": ApplicationStatus.accepted,
        "pitch": "I can build the React screens and keep the interface simple for students.",
        "link": None,
    },
    {
        "id": 505,
        "project": "p3",
        "slot": 1,
        "applicant": "student5",
        "status": ApplicationStatus.declined,
        "pitch": "Happy to help with testing, though I have not done formal QA before.",
        "link": None,
    },
    {
        "id": 506,
        "project": "p4",
        "slot": 0,
        "applicant": "student6",
        "status": ApplicationStatus.pending,
        "pitch": "I have wired sensors and written Python control loops for two robotics clubs.",
        "link": None,
    },
    {
        "id": 507,
        "project": "p5",
        "slot": 1,
        "applicant": "student7",
        "status": ApplicationStatus.withdrawn,
        "pitch": "I can help with visual design, but my schedule changed and I had to withdraw.",
        "link": None,
    },
    {
        "id": 508,
        "project": "p7",
        "slot": 1,
        "applicant": "student8",
        "status": ApplicationStatus.accepted,
        "pitch": "I can ship the API and database layer quickly; I have used FastAPI for two projects.",
        "link": None,
    },
    {
        "id": 509,
        "project": "p7",
        "slot": 0,
        "applicant": "student7",
        "status": ApplicationStatus.pending,
        "pitch": "Flutter is my main stack and I can build the whole mobile flow for the demo.",
        "link": None,
    },
    {
        "id": 510,
        "project": "p8",
        "slot": 1,
        "applicant": "student4",
        "status": ApplicationStatus.pending,
        "pitch": "I write clear technical docs and can turn the research notes into a readable report.",
        "link": None,
    },
    {
        "id": 511,
        "project": "p9",
        "slot": 1,
        "applicant": "student2",
        "status": ApplicationStatus.declined,
        "pitch": "I can help with product discovery and early user interviews.",
        "link": None,
    },
    {
        "id": 512,
        "project": "p10",
        "slot": 1,
        "applicant": "student1",
        "status": ApplicationStatus.pending,
        "pitch": "I can pick up Flutter quickly and help with the mobile attendance flow.",
        "link": None,
    },
    {
        "id": 513,
        "project": "p11",
        "slot": 1,
        "applicant": "student4",
        "status": ApplicationStatus.accepted,
        "pitch": "Documentation is my strength; I can own the user guide and API reference.",
        "link": None,
    },
    {
        "id": 514,
        "project": "p12",
        "slot": 0,
        "applicant": "student5",
        "status": ApplicationStatus.accepted,
        "pitch": "I can build the bracket UI in React and keep the state logic clean.",
        "link": None,
    },
    {
        "id": 515,
        "project": "p13",
        "slot": 1,
        "applicant": "student6",
        "status": ApplicationStatus.pending,
        "pitch": "I can help with the design, although I mostly work on embedded systems.",
        "link": None,
    },
    {
        "id": 516,
        "project": "p14",
        "slot": 0,
        "applicant": "student7",
        "status": ApplicationStatus.accepted,
        "pitch": "I have shipped two Flutter apps and can handle both iOS and Android builds.",
        "link": None,
    },
    {
        "id": 517,
        "project": "p14",
        "slot": 1,
        "applicant": "student8",
        "status": ApplicationStatus.accepted,
        "pitch": "I can own the sync API and keep the data model small and reliable.",
        "link": None,
    },
]


def _application_breakdown(applicant: User, slot: RoleSlot, project: Project) -> tuple[int, dict]:
    required = [skill.name for skill in slot.skills]
    user_skills = set(user_effective_skills(applicant))
    matched = [name for name in required if name in user_skills]
    missing = [name for name in required if name not in user_skills]

    skills_score = (len(matched) / len(required)) if required else 1.0
    availability_score = min(1.0, applicant.weekly_hours / slot.hrs_per_week)
    motivation_ok = project.type.value in (applicant.motivations or [])

    score = round(100 * (0.60 * skills_score + 0.25 * availability_score + 0.15 * (1.0 if motivation_ok else 0.0)))

    if required:
        skills_text = f"Covers {len(matched)}/{len(required)} required skills"
        if missing:
            skills_text += f" (missing: {', '.join(missing)})"
    else:
        skills_text = "No specific skills required"

    availability_text = (
        f"{applicant.weekly_hours}h/wk available vs {slot.hrs_per_week}h/wk needed"
    )
    motivation_text = (
        f"motivation matches {project.type.value}"
        if motivation_ok
        else f"motivation does not include {project.type.value}"
    )

    breakdown = {
        "score": score,
        "skills_matched": matched,
        "skills_missing": missing,
        "availability_ok": availability_score >= 1.0,
        "hours_needed": slot.hrs_per_week,
        "hours_available": applicant.weekly_hours,
        "motivation_ok": motivation_ok,
        "explanation": f"{skills_text}. {availability_text}. {motivation_text.capitalize()}.",
    }
    return score, breakdown


def ensure_guest(session: Session, settings: Settings) -> User:
    """Return the demo guest account, creating it if the database was not seeded."""
    user = session.scalar(select(User).where(User.email == GUEST_EMAIL))
    if user is not None:
        return user

    user = User(
        id=DEMO_USER_ID,
        email=GUEST_EMAIL,
        username="demo",
        password_hash=hash_password(GUEST_PASSWORD, settings.bcrypt_rounds),
        name="Demo Student",
        major="Computer Science",
        is_guest=True,
        availability_status=AvailabilityStatus.looking_for_team,
        weekly_hours=0,
        motivations=[],
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def seed_database(
    engine: Engine,
    session_local: sessionmaker[Session],
    *,
    reset: bool = False,
    settings: Settings | None = None,
) -> dict:
    settings = settings or get_settings()

    if reset:
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with session_local() as db:
        existing_users = db.scalar(select(func.count()).select_from(User)) or 0
        if existing_users and not reset:
            return {"seeded": False, "reason": "database not empty", "users": existing_users}

        categories: dict[str, SkillCategory] = {}
        for category_index, (category_name, _skill_names) in enumerate(
            SKILL_CATEGORIES, start=1
        ):
            category = SkillCategory(id=category_index, name=category_name)
            db.add(category)
            categories[category_name] = category
        db.flush()

        skills: dict[str, Skill] = {}
        skill_index = 0
        for category_name, skill_names in SKILL_CATEGORIES:
            for name in skill_names:
                skill_index += 1
                skill = Skill(
                    id=skill_index,
                    name=name,
                    category_id=categories[category_name].id,
                    is_custom=False,
                )
                db.add(skill)
                skills[name] = skill
        db.flush()

        users: dict[str, User] = {}
        password_hashes: dict[str, str] = {}
        for data in USERS:
            password = data.get("password", GUEST_PASSWORD)
            if password not in password_hashes:
                password_hashes[password] = hash_password(
                    password, settings.bcrypt_rounds
                )
            user = User(
                id=data["id"],
                email=data["email"],
                username=data["username"],
                password_hash=password_hashes[password],
                role=data.get("role", UserRole.student),
                name=data["name"],
                major=data["major"],
                is_guest=data["is_guest"],
                weekly_hours=data["hours"],
                motivations=data["motivations"],
                availability_status=data["status"],
            )
            user.skills = [skills[name] for name in data["skills"]]
            user.skill_categories = [
                categories[name] for name in data.get("categories", [])
            ]
            db.add(user)
            users[data["key"]] = user
        db.flush()

        projects: dict[str, Project] = {}
        slots: dict[tuple[str, int], RoleSlot] = {}
        for data in PROJECTS:
            owner = users[data["owner"]]
            project = Project(
                id=data["id"],
                owner_id=owner.id,
                title=data["title"],
                description=data["description"],
                type=data["type"],
                max_members=data["max_members"],
                status=data.get("status", ProjectStatus.active),
            )
            project.members.append(ProjectMember(user_id=owner.id))
            for slot_index, slot_data in enumerate(data["slots"]):
                slot = RoleSlot(
                    title=slot_data["title"],
                    category=slot_data["category"],
                    hrs_per_week=slot_data["hours"],
                    status=slot_data.get("status", SlotStatus.open),
                )
                slot.skills = [skills[name] for name in slot_data["skills"]]
                project.role_slots.append(slot)
                slots[(data["key"], slot_index)] = slot
            db.add(project)
            projects[data["key"]] = project
        db.flush()

        for data in APPLICATIONS:
            project = projects[data["project"]]
            slot = slots[(data["project"], data["slot"])]
            applicant = users[data["applicant"]]
            score, breakdown = _application_breakdown(applicant, slot, project)
            application = Application(
                id=data["id"],
                role_slot_id=slot.id,
                applicant_id=applicant.id,
                pitch=data["pitch"],
                link=data["link"],
                status=data["status"],
                score=score,
                breakdown=breakdown,
            )
            db.add(application)
        db.flush()

        # Accepted applications fill their slot and add the applicant to the team.
        for data in APPLICATIONS:
            if data["status"] != ApplicationStatus.accepted:
                continue
            project = projects[data["project"]]
            slot = slots[(data["project"], data["slot"])]
            applicant = users[data["applicant"]]
            slot.status = SlotStatus.filled
            slot.filled_by_user_id = applicant.id
            if all(member.user_id != applicant.id for member in project.members):
                project.members.append(
                    ProjectMember(user_id=applicant.id, role_slot_id=slot.id)
                )
        db.flush()

        for project in projects.values():
            if project.status == ProjectStatus.closed:
                continue
            open_slots = [slot for slot in project.role_slots if slot.status == SlotStatus.open]
            if not open_slots or len(project.members) >= project.max_members:
                project.status = ProjectStatus.full

        db.commit()

        return {
            "seeded": True,
            "skills": skill_index,
            "skill_categories": len(SKILL_CATEGORIES),
            "users": len(USERS),
            "projects": len(PROJECTS),
            "applications": len(APPLICATIONS),
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seed Teammate Matcher demo data.")
    parser.add_argument("--reset", action="store_true", help="drop and recreate all tables")
    parser.add_argument(
        "--if-empty",
        action="store_true",
        help="only seed when the database is empty (the default behaviour)",
    )
    args = parser.parse_args(argv)

    settings = get_settings()
    engine, session_local = create_engine_and_session(settings.database_url)
    result = seed_database(engine, session_local, reset=args.reset, settings=settings)
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
