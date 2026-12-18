from db.engine import get_session_maker
from db.models.settings import AppSettings

SETTINGS_ID = 1


async def get_settings() -> AppSettings:
    async with get_session_maker()() as session:
        settings = await session.get(AppSettings, SETTINGS_ID)
        if settings is None:
            settings = AppSettings(id=SETTINGS_ID)
            session.add(settings)
            await session.commit()
            await session.refresh(settings)
        return settings


async def update_settings(values: AppSettings) -> AppSettings:
    async with get_session_maker()() as session:
        settings = await session.get(AppSettings, SETTINGS_ID)
        if settings is None:
            settings = AppSettings(id=SETTINGS_ID)
            session.add(settings)
        settings.schedule_mode = values.schedule_mode
        settings.exact_days = values.exact_days
        settings.reminder_count = values.reminder_count
        await session.commit()
        await session.refresh(settings)
        return settings
