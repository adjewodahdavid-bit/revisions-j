from datetime import date
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class Revision(SQLModel, table=True):
    __tablename__ = "revisions"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    course_id: UUID = Field(index=True)
    position: int
    label: str = Field(max_length=20)
    due_date: date = Field(index=True)
    completed_on: date | None = Field(default=None)
