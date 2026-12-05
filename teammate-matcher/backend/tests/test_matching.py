"""Matching engine unit tests (pure functions, no database)."""

from app.matching import (
    GapProject,
    GapSlot,
    MatchProject,
    MatchSlot,
    MatchUser,
    compute_gap,
    compute_match,
)


def test_perfect_match_scores_100():
    user = MatchUser(
        weekly_hours=12,
        motivations=("hackathon",),
        skills=("Python", "SQL"),
    )
    slot = MatchSlot(hrs_per_week=10, required_skills=("Python", "SQL"))
    result = compute_match(user, slot, MatchProject(type="hackathon"))

    assert result["score"] == 100
    assert result["skills_matched"] == ["Python", "SQL"]
    assert result["skills_missing"] == []
    assert result["availability_ok"] is True
    assert result["motivation_ok"] is True
    assert "Covers 2/2 required skills" in result["explanation"]
    assert "12h/wk covers the 10h/wk needed" in result["explanation"]
    assert "you both want a hackathon" in result["explanation"]


def test_missing_skill_is_honest_in_explanation():
    user = MatchUser(weekly_hours=10, motivations=("startup",), skills=("Python",))
    slot = MatchSlot(hrs_per_week=10, required_skills=("Python", "Figma"))
    result = compute_match(user, slot, MatchProject(type="startup"))

    assert result["skills_matched"] == ["Python"]
    assert result["skills_missing"] == ["Figma"]
    assert result["score"] == 70
    assert "Covers 1/2 required skills" in result["explanation"]
    assert "missing: Figma" in result["explanation"]


def test_no_required_skills_counts_as_full_skills_score():
    user = MatchUser(weekly_hours=5, motivations=("research",), skills=())
    slot = MatchSlot(hrs_per_week=5, required_skills=())
    result = compute_match(user, slot, MatchProject(type="research"))

    assert result["score"] == 100
    assert result["skills_matched"] == []
    assert result["skills_missing"] == []
    assert "No specific skills required" in result["explanation"]


def test_zero_hours_scores_no_availability():
    user = MatchUser(weekly_hours=0, motivations=("hackathon",), skills=("Python",))
    slot = MatchSlot(hrs_per_week=10, required_skills=("Python",))
    result = compute_match(user, slot, MatchProject(type="hackathon"))

    assert result["availability_ok"] is False
    assert result["score"] == 75
    assert "0h/wk is below the 10h/wk needed" in result["explanation"]


def test_empty_profile_scores_zero_and_explains_gaps():
    user = MatchUser(weekly_hours=0, motivations=(), skills=())
    slot = MatchSlot(hrs_per_week=8, required_skills=("Figma",))
    result = compute_match(user, slot, MatchProject(type="startup"))

    assert result["score"] == 0
    assert result["skills_missing"] == ["Figma"]
    assert result["motivation_ok"] is False
    assert "missing: Figma" in result["explanation"]
    assert "Your motivations do not include startup" in result["explanation"]


def test_skill_matching_is_case_insensitive():
    user = MatchUser(weekly_hours=10, motivations=("startup",), skills=("python", "sql"))
    slot = MatchSlot(hrs_per_week=10, required_skills=("Python", "SQL"))
    result = compute_match(user, slot, MatchProject(type="startup"))

    assert result["skills_missing"] == []
    assert result["score"] == 100


def test_more_hours_than_needed_is_capped():
    user = MatchUser(weekly_hours=40, motivations=("startup",), skills=("Python",))
    slot = MatchSlot(hrs_per_week=5, required_skills=("Python",))
    result = compute_match(user, slot, MatchProject(type="startup"))

    assert result["score"] == 100
    assert result["availability_ok"] is True


def test_gap_analysis_lists_categories_and_uncovered_skills():
    gap = compute_gap(
        GapProject(
            open_slots=(
                GapSlot(category="backend", required_skills=("Python", "SQL")),
                GapSlot(category="ui_ux_design", required_skills=("Figma", "SQL")),
                GapSlot(category="backend", required_skills=("Docker",)),
            ),
            member_skills=("python",),
        )
    )

    assert gap["missing_categories"] == ["backend", "ui_ux_design"]
    assert gap["missing_skills"] == ["SQL", "Figma", "Docker"]


def test_gap_analysis_with_no_open_slots_is_empty():
    gap = compute_gap(GapProject(open_slots=(), member_skills=("Python",)))
    assert gap == {"missing_categories": [], "missing_skills": []}
