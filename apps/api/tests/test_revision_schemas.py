from datetime import date

import pytest
from api.schemas import CoursePayload, SettingsPayload
from pydantic import ValidationError


def test_settings_days_are_sorted() -> None:
    settings = SettingsPayload(exact_days=[7, 1, 3])
    assert settings.exact_days == [1, 3, 7]


def test_settings_reject_duplicate_days() -> None:
    with pytest.raises(ValidationError):
        SettingsPayload(exact_days=[1, 1])


def test_settings_reject_non_positive_days() -> None:
    with pytest.raises(ValidationError):
        SettingsPayload(exact_days=[0])


def test_course_override_requires_a_mode() -> None:
    with pytest.raises(ValidationError):
        CoursePayload(
            title="Cours",
            content="Contenu",
            start_date=date(2026, 1, 1),
            use_global_schedule=False,
        )


def test_course_count_override_is_valid() -> None:
    payload = CoursePayload(
        title="Cours",
        content="Contenu",
        start_date=date(2026, 1, 1),
        use_global_schedule=False,
        schedule_mode="count",
        reminder_count=4,
    )
    assert payload.reminder_count == 4


def test_course_exact_override_requires_days() -> None:
    with pytest.raises(ValidationError):
        CoursePayload(
            title="Cours",
            content="Contenu",
            start_date=date(2026, 1, 1),
            use_global_schedule=False,
            schedule_mode="exact",
        )
