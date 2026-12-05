from sqlalchemy import func, select

from app.config import Settings
from app.db import create_engine_and_session
from app.enums import ApplicationStatus, ProjectStatus, SlotStatus, UserRole
from app.models import Application, Project, Skill, SkillCategory, User
from app.security import verify_password
from app.seed import GUEST_EMAIL, seed_database


def test_seed_database(tmp_path):
    settings = Settings(
        database_url=f"sqlite:///{tmp_path / 'seed.db'}",
        jwt_secret="test-secret",
        bcrypt_rounds=4,
    )
    engine, session_local = create_engine_and_session(settings.database_url)

    result = seed_database(engine, session_local, reset=True, settings=settings)
    assert result["seeded"] is True

    with session_local() as db:
        assert db.scalar(select(func.count()).select_from(Skill)) == 20
        assert db.scalar(select(func.count()).select_from(User)) == 11
        assert db.scalar(select(func.count()).select_from(Project)) == 15
        assert db.scalar(select(func.count()).select_from(Application)) == 17

        statuses = set(db.scalars(select(Application.status)).all())
        assert statuses == {
            ApplicationStatus.pending,
            ApplicationStatus.accepted,
            ApplicationStatus.declined,
            ApplicationStatus.withdrawn,
        }

        demo = db.scalar(select(User).where(User.email == GUEST_EMAIL))
        assert demo is not None
        assert demo.username == "demo"
        assert demo.is_guest is True
        admin = db.scalar(select(User).where(User.username == "admin"))
        assert admin is not None
        assert admin.role == UserRole.admin
        assert db.scalar(select(func.count()).select_from(SkillCategory)) == 9
        assert db.scalar(select(func.count(func.distinct(User.username)))) == 11
        assert verify_password("demo1234", demo.password_hash)

        projects = db.scalars(select(Project)).all()
        assert len(projects) == 15
        for project in projects:
            assert 2 <= len(project.role_slots) <= 3
            assert len(project.members) >= 1
            assert any(member.user_id == project.owner_id for member in project.members)

        full = [project for project in projects if project.status == ProjectStatus.full]
        closed = [project for project in projects if project.status == ProjectStatus.closed]
        assert len(full) == 1
        assert len(closed) == 1

        accepted = db.scalars(
            select(Application).where(Application.status == ApplicationStatus.accepted)
        ).all()
        assert accepted
        for application in accepted:
            slot = application.role_slot
            assert slot.status == SlotStatus.filled
            assert slot.filled_by_user_id == application.applicant_id

    # A second run without --reset must not duplicate data.
    second = seed_database(engine, session_local, settings=settings)
    assert second["seeded"] is False

    engine.dispose()
