from datetime import timedelta

from api.routers.api.revision import courses as courses_module
from api.routers.api.revision import dashboard as dashboard_module
from api.routers.api.revision import notifications as notifications_module
from api.routers.api.revision import settings as settings_module
from api.scheduling import utc_today
from conftest import build_app
from db.models.course import Course
from db.models.revision import Revision
from db.models.settings import AppSettings
from fastapi.testclient import TestClient


def make_course() -> Course:
    return Course(
        title="Algorithmique", content="Contenu du cours", start_date=utc_today()
    )


def make_revision(course: Course, **values) -> Revision:
    return Revision(
        course_id=course.id,
        position=values.pop("position", 0),
        label=values.pop("label", "J1"),
        due_date=values.pop("due_date", utc_today()),
        **values,
    )


def test_list_courses_includes_revisions(monkeypatch) -> None:
    course = make_course()
    revision = make_revision(course)

    async def fake_courses() -> list[Course]:
        return [course]

    async def fake_revisions() -> list[Revision]:
        return [revision]

    monkeypatch.setattr(courses_module, "read_courses", fake_courses)
    monkeypatch.setattr(courses_module, "read_revisions", fake_revisions)
    response = TestClient(build_app()).get("/api/courses")
    assert response.status_code == 200
    assert response.json()[0]["title"] == "Algorithmique"
    assert response.json()[0]["revisions"][0]["label"] == "J1"


def test_create_course_generates_the_global_schedule(monkeypatch) -> None:
    captured = {}

    async def fake_settings() -> AppSettings:
        return AppSettings(schedule_mode="exact", exact_days=[1, 3], reminder_count=2)

    async def fake_insert(course: Course, revisions: list[Revision]) -> Course:
        captured["revisions"] = revisions
        return course

    monkeypatch.setattr(courses_module, "get_settings", fake_settings)
    monkeypatch.setattr(courses_module, "insert_course", fake_insert)
    response = TestClient(build_app()).post(
        "/api/courses",
        json={
            "title": "Algorithmique",
            "content": "Contenu du cours",
            "start_date": "2026-01-01",
        },
    )
    assert response.status_code == 201
    assert [revision.label for revision in captured["revisions"]] == ["J1", "J3"]
    assert response.json()["revisions"][0]["due_date"] == "2026-01-02"


def test_dashboard_separates_due_overdue_upcoming_and_completed(monkeypatch) -> None:
    course = make_course()
    today = utc_today()
    revisions = [
        make_revision(course, label="J1", due_date=today),
        make_revision(
            course, position=1, label="J2", due_date=today - timedelta(days=1)
        ),
        make_revision(
            course, position=2, label="J3", due_date=today + timedelta(days=1)
        ),
        make_revision(
            course,
            position=3,
            label="J4",
            due_date=today - timedelta(days=2),
            completed_on=today,
        ),
    ]

    async def fake_courses() -> list[Course]:
        return [course]

    async def fake_revisions() -> list[Revision]:
        return revisions

    monkeypatch.setattr(dashboard_module, "list_courses", fake_courses)
    monkeypatch.setattr(dashboard_module, "list_revisions", fake_revisions)
    response = TestClient(build_app()).get("/api/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert len(data["due"]) == 1
    assert len(data["overdue"]) == 1
    assert len(data["upcoming"]) == 1
    assert len(data["completed"]) == 1


def test_today_notifications_count_only_unfinished_revisions_due_today(
    monkeypatch,
) -> None:
    course = make_course()
    today = utc_today()
    revisions = [
        make_revision(course, label="J1", due_date=today),
        make_revision(
            course, position=1, label="J2", due_date=today - timedelta(days=1)
        ),
        make_revision(
            course, position=2, label="J3", due_date=today, completed_on=today
        ),
    ]

    async def fake_courses() -> list[Course]:
        return [course]

    async def fake_revisions() -> list[Revision]:
        return revisions

    monkeypatch.setattr(notifications_module, "list_courses", fake_courses)
    monkeypatch.setattr(notifications_module, "list_revisions", fake_revisions)
    response = TestClient(build_app()).get("/api/notifications/today")
    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert response.json()["revisions"][0]["label"] == "J1"


def test_settings_can_be_read_and_updated(monkeypatch) -> None:
    async def fake_read() -> AppSettings:
        return AppSettings(schedule_mode="exact", exact_days=[1, 3], reminder_count=2)

    async def fake_write(values: AppSettings) -> AppSettings:
        return values

    async def fake_courses() -> list[Course]:
        return []

    monkeypatch.setattr(settings_module, "read_settings", fake_read)
    monkeypatch.setattr(settings_module, "write_settings", fake_write)
    monkeypatch.setattr(settings_module, "read_courses", fake_courses)
    client = TestClient(build_app())
    assert client.get("/api/settings").json()["exact_days"] == [1, 3]
    response = client.put(
        "/api/settings",
        json={"schedule_mode": "count", "reminder_count": 4, "exact_days": [1, 3]},
    )
    assert response.status_code == 200
    assert response.json()["schedule_mode"] == "count"
    assert response.json()["reminder_count"] == 4


def test_complete_revision_marks_it_done(monkeypatch) -> None:
    course = make_course()
    revision = make_revision(course)

    async def fake_done(revision_id, course_id, completed_on) -> Revision:
        revision.completed_on = completed_on
        return revision

    monkeypatch.setattr(courses_module, "mark_revision_done", fake_done)
    response = TestClient(build_app()).post(
        f"/api/courses/{course.id}/revisions/{revision.id}/done"
    )
    assert response.status_code == 200
    assert response.json()["completed_on"] is not None


def test_global_settings_update_recalculates_only_global_courses(monkeypatch) -> None:
    global_course = make_course()
    custom_course = Course(
        title="Personnalisé",
        content="Contenu",
        start_date=utc_today(),
        use_global_schedule=False,
        schedule_mode="exact",
        exact_days=[2],
    )
    saved = []

    async def fake_write(values: AppSettings) -> AppSettings:
        return values

    async def fake_courses() -> list[Course]:
        return [global_course, custom_course]

    async def fake_save(course: Course, pending: list[Revision]) -> Course:
        saved.append((course, pending))
        return course

    monkeypatch.setattr(settings_module, "write_settings", fake_write)
    monkeypatch.setattr(settings_module, "read_courses", fake_courses)
    monkeypatch.setattr(settings_module, "save_course", fake_save)
    response = TestClient(build_app()).put(
        "/api/settings",
        json={"schedule_mode": "exact", "exact_days": [1, 4], "reminder_count": 2},
    )
    assert response.status_code == 200
    assert len(saved) == 1
    assert saved[0][0].id == global_course.id
    assert [revision.label for revision in saved[0][1]] == ["J1", "J4"]
