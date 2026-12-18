from db.accessors.courses import list_courses
from db.accessors.revisions import list_revisions
from fastapi import APIRouter

from api.responses import dashboard_revision
from api.scheduling import utc_today
from api.schemas import NotificationResponse

router = APIRouter()


@router.get(
    "/today",
    operation_id="get_today_notifications",
    response_model=NotificationResponse,
)
async def get_today_notifications_route() -> NotificationResponse:
    courses = await list_courses()
    revisions = await list_revisions()
    by_id = {course.id: course for course in courses}
    today = utc_today()
    items = [
        dashboard_revision(by_id[revision.course_id], revision)
        for revision in revisions
        if revision.course_id in by_id
        and revision.completed_on is None
        and revision.due_date == today
    ]
    return NotificationResponse(count=len(items), revisions=items)
