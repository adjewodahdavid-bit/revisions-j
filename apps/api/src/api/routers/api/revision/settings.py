from db.accessors.courses import list_courses as read_courses
from db.accessors.courses import update_course as save_course
from db.accessors.settings import get_settings as read_settings
from db.accessors.settings import update_settings as write_settings
from db.models.settings import AppSettings
from fastapi import APIRouter

from api.scheduling import revisions_for_course
from api.schemas import SettingsPayload, SettingsResponse

router = APIRouter()


@router.get("", operation_id="get_settings", response_model=SettingsResponse)
async def get_settings_route() -> SettingsResponse:
    settings = await read_settings()
    return SettingsResponse.model_validate(settings, from_attributes=True)


@router.put("", operation_id="update_settings", response_model=SettingsResponse)
async def update_settings_route(payload: SettingsPayload) -> SettingsResponse:
    values = AppSettings(id=1, **payload.model_dump())
    settings = await write_settings(values)
    courses = await read_courses()
    for course in courses:
        if course.use_global_schedule:
            await save_course(course, revisions_for_course(course, settings))
    return SettingsResponse.model_validate(settings, from_attributes=True)
