from dishka import Provider, Scope, provide

from src.config import AppSettings, get_settings


class SettingsProvider(Provider):
    @provide(scope=Scope.APP)
    def get_app_settings(self) -> AppSettings:
        return get_settings()
