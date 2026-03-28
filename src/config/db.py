from pydantic import BaseModel, SecretStr


class PostgresConfig(BaseModel):
    """
    Configuration for PostgreSQL database connection.
    """

    host: str
    port: int = 5432
    username: str
    password: SecretStr
    database: str

    def to_sync_dsn(self) -> str:
        return f'postgresql+psycopg://{self.username}:{self.password.get_secret_value()}@{self.netloc}/{self.database}'

    def to_async_dsn(self) -> str:
        return f'postgresql+psycopg://{self.username}:{self.password.get_secret_value()}@{self.netloc}/{self.database}'

    @property
    def netloc(self) -> str:
        if ':' in self.host:
            return self.host
        return f'{self.host}:{self.port}'  # pragma: no cover
