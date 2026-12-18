from datetime import date, datetime
from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

ScheduleMode = Literal["exact", "count"]
DEFAULT_EXACT_DAYS = [1, 3, 7, 14, 30]


def validate_days(value: list[int] | None) -> list[int] | None:
    if value is None:
        return None
    if any(day <= 0 or day > 3650 for day in value):
        raise ValueError("Les jours doivent être compris entre 1 et 3650.")
    if len(set(value)) != len(value):
        raise ValueError("Les jours de révision doivent être uniques.")
    return sorted(value)


class SettingsPayload(BaseModel):
    schedule_mode: ScheduleMode = "exact"
    exact_days: list[int] = Field(default_factory=lambda: DEFAULT_EXACT_DAYS.copy())
    reminder_count: int = Field(default=5, ge=0, le=100)

    @field_validator("exact_days")
    @classmethod
    def days_are_valid(cls, value: list[int]) -> list[int]:
        validated = validate_days(value)
        assert validated is not None
        return validated


class SettingsResponse(BaseModel):
    schedule_mode: ScheduleMode
    exact_days: list[int]
    reminder_count: int

    @field_validator("exact_days")
    @classmethod
    def days_are_valid(cls, value: list[int]) -> list[int]:
        validated = validate_days(value)
        assert validated is not None
        return validated


class CoursePayload(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    start_date: date
    use_global_schedule: bool = True
    schedule_mode: ScheduleMode | None = None
    exact_days: list[int] | None = None
    reminder_count: int | None = Field(default=None, ge=0, le=100)

    @field_validator("exact_days")
    @classmethod
    def days_are_valid(cls, value: list[int] | None) -> list[int] | None:
        return validate_days(value)

    @model_validator(mode="after")
    def override_is_complete(self) -> Self:
        if not self.use_global_schedule:
            if self.schedule_mode is None:
                raise ValueError(
                    "Le mode de planification est requis pour un cours personnalisé."
                )
            if self.schedule_mode == "exact" and self.exact_days is None:
                raise ValueError("Les jours exacts sont requis en mode exact.")
            if self.schedule_mode == "count" and self.reminder_count is None:
                raise ValueError("Le nombre de rappels est requis en mode nombre.")
        return self


class RevisionResponse(BaseModel):
    id: UUID
    course_id: UUID
    position: int
    label: str
    due_date: date
    completed_on: date | None


class CourseResponse(BaseModel):
    id: UUID
    title: str
    content: str
    start_date: date
    use_global_schedule: bool
    schedule_mode: ScheduleMode | None
    exact_days: list[int] | None
    reminder_count: int | None
    created_at: datetime
    revisions: list[RevisionResponse]


class DashboardRevision(BaseModel):
    id: UUID
    course_id: UUID
    course_title: str
    position: int
    label: str
    due_date: date
    completed_on: date | None


class DashboardResponse(BaseModel):
    due: list[DashboardRevision]
    overdue: list[DashboardRevision]
    upcoming: list[DashboardRevision]
    completed: list[DashboardRevision]


class NotificationResponse(BaseModel):
    count: int
    revisions: list[DashboardRevision]
