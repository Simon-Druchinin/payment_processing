from typing import TYPE_CHECKING

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.config.web import WebConfig

if TYPE_CHECKING:
    from src.config.db import PostgresConfig


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=('.env.template', '.env'),
        env_file_encoding='utf-8',
        env_nested_delimiter='__',
        case_sensitive=False,
        extra='ignore',
    )

    # Database configuration
    db: PostgresConfig

    # Web-application configuration
    web: WebConfig = Field(default_factory=WebConfig)
