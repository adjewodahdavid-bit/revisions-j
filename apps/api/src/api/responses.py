from typing import cast

from db.models.course import Course
from db.models.revision import Revision

from api.schemas import (
    CourseResponse,
    DashboardRevision,
    RevisionResponse,
    ScheduleMode,
)


def revision_response(revision: Revision) -> RevisionResponse:
    return RevisionResponse(
        id=revision.id,
        course_id=revision.course_id,
        position=revision.position,
        label=revision.label,
        due_date=revision.due_date,
        completed_on=revision.completed_on,
    )


def course_response(course: Course, revisions: list[Revision]) -> CourseResponse:
    return CourseResponse(
        id=course.id,
        title=course.title,
        content=course.content,
        start_date=course.start_date,
        use_global_schedule=course.use_global_schedule,
        schedule_mode=cast(ScheduleMode | None, course.schedule_mode),
        exact_days=course.exact_days,
        reminder_count=course.reminder_count,
        created_at=course.created_at,
        revisions=[revision_response(revision) for revision in revisions],
    )


def dashboard_revision(course: Course, revision: Revision) -> DashboardRevision:
    return DashboardRevision(
        id=revision.id,
        course_id=revision.course_id,
        course_title=course.title,
        position=revision.position,
        label=revision.label,
        due_date=revision.due_date,
        completed_on=revision.completed_on,
    )
