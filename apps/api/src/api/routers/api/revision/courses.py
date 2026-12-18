from typing import Annotated
from uuid import UUID

from db.accessors.courses import create_course as insert_course
from db.accessors.courses import delete_course as remove_course
from db.accessors.courses import get_course as read_course
from db.accessors.courses import list_courses as read_courses
from db.accessors.courses import update_course as save_course
from db.accessors.revisions import list_revisions as read_revisions
from db.accessors.revisions import list_revisions_for_course as read_course_revisions
from db.accessors.revisions import mark_revision_done
from db.accessors.settings import get_settings
from db.models.course import Course
from db.models.revision import Revision
from fastapi import APIRouter, HTTPException, Path, Response

from api.responses import course_response, revision_response
from api.scheduling import revisions_for_course, utc_today
from api.schemas import CoursePayload, CourseResponse, RevisionResponse

router = APIRouter()


@router.get("", operation_id="list_courses", response_model=list[CourseResponse])
async def list_courses_route() -> list[CourseResponse]:
    courses = await read_courses()
    revisions = await read_revisions()
    by_course: dict[UUID, list[Revision]] = {}
    for revision in revisions:
        by_course.setdefault(revision.course_id, []).append(revision)
    return [course_response(course, by_course.get(course.id, [])) for course in courses]


@router.post(
    "", operation_id="create_course", response_model=CourseResponse, status_code=201
)
async def create_course_route(payload: CoursePayload) -> CourseResponse:
    settings = await get_settings()
    course = Course(
        title=payload.title,
        content=payload.content,
        start_date=payload.start_date,
        use_global_schedule=payload.use_global_schedule,
        schedule_mode=payload.schedule_mode,
        exact_days=payload.exact_days,
        reminder_count=payload.reminder_count,
    )
    revisions = revisions_for_course(course, settings)
    created = await insert_course(course, revisions)
    return course_response(created, revisions)


@router.get("/{course_id}", operation_id="get_course", response_model=CourseResponse)
async def get_course_route(course_id: Annotated[UUID, Path()]) -> CourseResponse:
    course = await read_course(course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Cours introuvable.")
    revisions = await read_course_revisions(course_id)
    return course_response(course, revisions)


@router.put("/{course_id}", operation_id="update_course", response_model=CourseResponse)
async def update_course_route(
    course_id: Annotated[UUID, Path()],
    payload: CoursePayload,
) -> CourseResponse:
    existing = await read_course(course_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Cours introuvable.")
    settings = await get_settings()
    course = Course(
        id=course_id,
        title=payload.title,
        content=payload.content,
        start_date=payload.start_date,
        use_global_schedule=payload.use_global_schedule,
        schedule_mode=payload.schedule_mode,
        exact_days=payload.exact_days,
        reminder_count=payload.reminder_count,
        created_at=existing.created_at,
    )
    pending = revisions_for_course(course, settings)
    updated = await save_course(course, pending)
    if updated is None:
        raise HTTPException(status_code=404, detail="Cours introuvable.")
    revisions = await read_course_revisions(course_id)
    return course_response(updated, revisions)


@router.delete("/{course_id}", operation_id="delete_course", status_code=204)
async def delete_course_route(course_id: Annotated[UUID, Path()]) -> Response:
    deleted = await remove_course(course_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Cours introuvable.")
    return Response(status_code=204)


@router.post(
    "/{course_id}/revisions/{revision_id}/done",
    operation_id="complete_revision",
    response_model=RevisionResponse,
)
async def complete_revision_route(
    course_id: Annotated[UUID, Path()],
    revision_id: Annotated[UUID, Path()],
) -> RevisionResponse:
    revision = await mark_revision_done(revision_id, course_id, utc_today())
    if revision is None:
        raise HTTPException(status_code=404, detail="Révision introuvable.")
    return revision_response(revision)
