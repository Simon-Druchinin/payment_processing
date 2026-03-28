from functools import cache

from src.config.settings import AppSettings

__all__ = [
    'AppSettings',
    'get_settings',
]


@cache
def get_settings() -> AppSettings:
    """
    Получить настройки приложения.
    Returns:
        AppSettings: Настройки приложения.
    """

    return AppSettings()
