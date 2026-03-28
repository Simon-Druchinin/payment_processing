from pydantic import BaseModel


class WebConfig(BaseModel):
    """Web configuration for unicorn."""

    host: str = 'localhost'
    port: int = 8080
    debug: bool = False
    n_workers: int = 1
    autoreload: bool = False
