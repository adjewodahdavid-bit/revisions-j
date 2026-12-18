from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from db.models.course import Course
from db.models.revision import Revision
from db.models.settings import AppSettings

EXACT = "exact"
COUNT = "count"
DEFAULT_EXACT_DAYS = [1, 3, 7, 14, 30]


def utc_today() -> date:
    return datetime.now(UTC).date()


def automatic_days(count: int) -> list[int]:
    if count <= 0:
        return []
    days = DEFAULT_EXACT_DAYS.copy()
    while len(days) < count:
        days.append(days[-1] * 2)
    return days[:count]


def effective_schedule(
    course: Course, settings: AppSettings
) -> tuple[str, list[int], int]:
    if course.use_global_schedule:
        return settings.schedule_mode, settings.exact_days, settings.reminder_count
    return (
        course.schedule_mode or EXACT,
        course.exact_days or [],
        course.reminder_count or 0,
    )


def days_for_schedule(
    mode: str, exact_days: list[int] | None, reminder_count: int | None
) -> list[int]:
    if mode == EXACT:
        return sorted(set(exact_days or []))
    return automatic_days(reminder_count or 0)


def build_revisions(
    course_id: UUID, start_date: date, days: list[int]
) -> list[Revision]:
    return [
        Revision(
            course_id=course_id,
            position=position,
            label=f"J{day}",
            due_date=start_date + timedelta(days=day),
        )
        for position, day in enumerate(days)
    ]


def revisions_for_course(course: Course, settings: AppSettings) -> list[Revision]:
    mode, exact_days, reminder_count = effective_schedule(course, settings)
    days = days_for_schedule(mode, exact_days, reminder_count)
    return build_revisions(course.id, course.start_date, days)
