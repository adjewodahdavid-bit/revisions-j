from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


class AppSettings(SQLModel, table=True):
    __tablename__ = "app_settings"

    id: int = Field(default=1, primary_key=True)
    schedule_mode: str = Field(default="exact", max_length=10)
    exact_days: list[int] = Field(
        default_factory=lambda: [1, 3, 7, 14, 30],
        sa_column=Column(JSON, nullable=False),
    )
    reminder_count: int = Field(default=5, ge=0, le=100)
