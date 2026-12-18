from datetime import date

from api.scheduling import (
    automatic_days,
    build_revisions,
    days_for_schedule,
    effective_schedule,
    revisions_for_course,
)
from db.models.course import Course
from db.models.settings import AppSettings


def test_automatic_days_follow_the_classic_sequence() -> None:
    assert automatic_days(0) == []
    assert automatic_days(3) == [1, 3, 7]
    assert automatic_days(7) == [1, 3, 7, 14, 30, 60, 120]


def test_exact_days_are_sorted_and_unique() -> None:
    assert days_for_schedule("exact", [7, 1, 7, 3], None) == [1, 3, 7]


def test_global_schedule_is_used_by_default() -> None:
    course = Course(title="Cours", content="Contenu", start_date=date(2026, 1, 1))
    settings = AppSettings(schedule_mode="count", reminder_count=3)
    assert effective_schedule(course, settings) == ("count", [1, 3, 7, 14, 30], 3)
    revisions = revisions_for_course(course, settings)
    assert [revision.label for revision in revisions] == ["J1", "J3", "J7"]
    assert revisions[0].due_date == date(2026, 1, 2)


def test_course_schedule_overrides_the_global_default() -> None:
    course = Course(
        title="Cours",
        content="Contenu",
        start_date=date(2026, 1, 1),
        use_global_schedule=False,
        schedule_mode="exact",
        exact_days=[2, 5],
    )
    settings = AppSettings(schedule_mode="count", reminder_count=5)
    revisions = revisions_for_course(course, settings)
    assert [revision.label for revision in revisions] == ["J2", "J5"]
    assert [revision.due_date for revision in revisions] == [
        date(2026, 1, 3),
        date(2026, 1, 6),
    ]


def test_build_revisions_uses_j_labels_and_positions() -> None:
    course_id = Course(title="Cours", content="Contenu", start_date=date(2026, 1, 1)).id
    revisions = build_revisions(course_id, date(2026, 1, 1), [1, 3])
    assert [(revision.position, revision.label) for revision in revisions] == [
        (0, "J1"),
        (1, "J3"),
    ]
    assert all(revision.course_id == course_id for revision in revisions)
