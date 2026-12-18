from db.accessors.courses import list_courses
from db.accessors.revisions import list_revisions
from fastapi import APIRouter

from api.responses import dashboard_revision
from api.scheduling import utc_today
from api.schemas import DashboardResponse

router = APIRouter()


@router.get("", operation_id="get_dashboard", response_model=DashboardResponse)
async def get_dashboard_route() -> DashboardResponse:
    courses = await list_courses()
    revisions = await list_revisions()
    by_id = {course.id: course for course in courses}
    today = utc_today()
    due = []
    overdue = []
    upcoming = []
    completed = []
    for revision in revisions:
        course = by_id.get(revision.course_id)
        if course is None:
            continue
        item = dashboard_revision(course, revision)
        if revision.completed_on is not None:
            completed.append(item)
        elif revision.due_date == today:
            due.append(item)
        elif revision.due_date < today:
            overdue.append(item)
        else:
            upcoming.append(item)
    completed.sort(key=lambda item: (item.completed_on, item.due_date), reverse=True)
    return DashboardResponse(
        due=due, overdue=overdue, upcoming=upcoming, completed=completed[:20]
    )
