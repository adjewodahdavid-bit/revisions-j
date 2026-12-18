from datetime import date
from uuid import UUID

from sqlmodel import SQLModel, select

from db.engine import get_session_maker
from db.models.revision import Revision

REVISION_TABLE = SQLModel.metadata.tables["revisions"]


async def list_revisions() -> list[Revision]:
    async with get_session_maker()() as session:
        result = await session.execute(
            select(Revision).order_by(
                REVISION_TABLE.c.due_date,
                REVISION_TABLE.c.position,
            )
        )
        return list(result.scalars().all())


async def list_revisions_for_course(course_id: UUID) -> list[Revision]:
    async with get_session_maker()() as session:
        result = await session.execute(
            select(Revision)
            .where(REVISION_TABLE.c.course_id == course_id)
            .order_by(
                REVISION_TABLE.c.due_date,
                REVISION_TABLE.c.position,
            )
        )
        return list(result.scalars().all())


async def mark_revision_done(
    revision_id: UUID, course_id: UUID, completed_on: date
) -> Revision | None:
    async with get_session_maker()() as session:
        revision = await session.get(Revision, revision_id)
        if revision is None or revision.course_id != course_id:
            return None
        revision.completed_on = completed_on
        await session.commit()
        await session.refresh(revision)
        return revision
