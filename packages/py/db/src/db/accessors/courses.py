from uuid import UUID

from sqlalchemy import delete, select
from sqlmodel import SQLModel

from db.engine import get_session_maker
from db.models.course import Course
from db.models.revision import Revision

COURSE_TABLE = SQLModel.metadata.tables["courses"]
REVISION_TABLE = SQLModel.metadata.tables["revisions"]


async def list_courses() -> list[Course]:
    async with get_session_maker()() as session:
        result = await session.execute(
            select(Course).order_by(
                COURSE_TABLE.c.created_at,
                COURSE_TABLE.c.title,
            )
        )
        return list(result.scalars().all())


async def get_course(course_id: UUID) -> Course | None:
    async with get_session_maker()() as session:
        return await session.get(Course, course_id)


async def create_course(course: Course, revisions: list[Revision]) -> Course:
    async with get_session_maker()() as session:
        session.add(course)
        session.add_all(revisions)
        await session.commit()
        await session.refresh(course)
        return course


async def update_course(
    course: Course, pending_revisions: list[Revision]
) -> Course | None:
    async with get_session_maker()() as session:
        stored = await session.get(Course, course.id)
        if stored is None:
            return None
        stored.title = course.title
        stored.content = course.content
        stored.start_date = course.start_date
        stored.use_global_schedule = course.use_global_schedule
        stored.schedule_mode = course.schedule_mode
        stored.exact_days = course.exact_days
        stored.reminder_count = course.reminder_count
        await session.execute(
            delete(Revision).where(
                REVISION_TABLE.c.course_id == course.id,
                REVISION_TABLE.c.completed_on.is_(None),
            )
        )
        session.add_all(pending_revisions)
        await session.commit()
        await session.refresh(stored)
        return stored


async def delete_course(course_id: UUID) -> bool:
    async with get_session_maker()() as session:
        stored = await session.get(Course, course_id)
        if stored is None:
            return False
        await session.execute(
            delete(Revision).where(REVISION_TABLE.c.course_id == course_id)
        )
        await session.execute(delete(Course).where(COURSE_TABLE.c.id == course_id))
        await session.commit()
        return True
