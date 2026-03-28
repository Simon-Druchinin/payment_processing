# payment_processing

Скелет асинхронного сервиса процессинга платежей: FastAPI, DI через [dishka](https://github.com/reagento/dishka), настройки через [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/), структурированные логи — [structlog](https://www.structlog.org/).

В зависимостях заложены **SQLAlchemy** (async), **Alembic**, **FastStream** (RabbitMQ) — подключение к БД и брокеру можно нарастить поверх этого каркаса.

## Требования

- **Python** ≥ 3.14
- **[uv](https://docs.astral.sh/uv/)** — установка зависимостей и запуск команд
- **[just](https://github.com/casey/just)** — задачи из `justfile`

## Быстрый старт

```bash
uv sync
cp .env.template .env # при необходимости отредактируйте .env
uv run just server
```

## Структура проекта

```
src/
  __main__.py      # точка входа: uvicorn + create_app
  app.py           # FastAPI-приложение, lifespan, dishka
  config/          # AppSettings, PostgresConfig, WebConfig
  common/di/       # контейнер dishka, провайдеры
```
