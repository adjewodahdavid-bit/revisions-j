from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


class Course(SQLModel, table=True):
    __tablename__ = "courses"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str = Field(max_length=200)
    content: str
    start_date: date
    use_global_schedule: bool = Field(default=True)
    schedule_mode: str | None = Field(default=None, max_length=10)
    exact_days: list[int] | None = Field(
        default=None, sa_column=Column(JSON, nullable=True)
    )
    reminder_count: int | None = Field(default=None, ge=0, le=100)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
