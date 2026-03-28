---
description:
alwaysApply: true
---

# Agent instructions — mkk-luna

Guidance for AI assistants and contributors working on this codebase.

## Runtime

- **Python:** 3.14+ (`requires-python` in `pyproject.toml`).
- Prefer modern syntax and stdlib features available on 3.14 when they simplify code; do not target older Python versions.

## Python 3.14 code style

- **Formatting and linting:** Treat **[Ruff](https://docs.astral.sh/ruff/)** (`pyproject.toml`) as the baseline—line length **99**, **single quotes** for strings, isort with `src` / `tests` as first-party. Do not fight the formatter; fix Ruff findings in files you touch.
- **Typing:** Use **PEP 695** `type` aliases where appropriate; use `X | Y` and `list[str]`-style builtins (not `Optional`, `List`, etc.). Keep annotations compatible with **mypy** + **pydantic.mypy** as configured in the repo.
- **Annotations (PEP 649 / PEP 749):** Annotations are **deferred** by default—forward references often need **no** string quotes. Prefer normal type references when tools and mypy accept them; use `annotationlib.get_annotations(..., format=...)` only when you truly need runtime introspection in a specific format. If a third-party library still mis-handles deferred annotations, follow its docs or the [Porting to Python 3.14](https://docs.python.org/3.14/whatsnew/3.14.html) guidance rather than reverting the whole codebase to string annotations.
- **Template strings (PEP 750, `t'…'`):** Use **t-strings** when you need **structured** templates (separate static text vs interpolations)—for example safe HTML/SQL/logging pipelines or small internal DSLs. Use ordinary **f-strings** for simple eager formatting (messages, debug text, ordinary concatenation). Do not replace every f-string with t-strings; use t-strings where the `Template` / `Interpolation` model adds real value.
- **Exceptions (PEP 758):** You may use `except E` / `except* E` **without parentheses** when catching a single exception type; keep style consistent within a module.
- **Standard library:** Prefer **3.14 stdlib** where it reduces dependencies (e.g. [compression.zstd](https://docs.python.org/3.14/library/compression.zstd.html) if you need Zstandard). For **asyncio**, use the documented introspection APIs when debugging or building tooling instead of private internals.
- **Concurrency:** **Multiple interpreters** (`concurrent.interpreters`, `InterpreterPoolExecutor`) and **free-threaded** builds are optional deployment concerns—do not assume them in library-style domain code unless the project explicitly targets them. Default to **asyncio** + thread pools for blocking I/O as in the rest of the stack section.
- **Compatibility:** Do not reintroduce `from __future__ import annotations` solely out of habit; only use it when there is a clear, documented reason (e.g. working around a specific tool bug).

## Stack (authoritative)

| Area | Choice |
|------|--------|
| HTTP API | **FastAPI** |
| Validation & settings | **Pydantic v2** (`pydantic`, `pydantic-settings`) |
| Database ORM | **SQLAlchemy 2.0** in **async** mode (`sqlalchemy[asyncio]`) |
| Database | **PostgreSQL** (driver via async-capable URL, e.g. `postgresql+psycopg://…`) |
| Messaging | **RabbitMQ** via **FastStream** (`faststream[rabbit]`) |
| Migrations | **Alembic** |
| Containers | **Docker** + **docker-compose** |

Other pinned tooling in this repo includes **Ruff**, **mypy** (with `pydantic.mypy`), **Dishka** for DI, and **structlog** for logging—follow existing patterns when touching those areas.

## Architecture principles

- **Async end-to-end** for I/O: FastAPI handlers, DB sessions, and message consumers should use `async`/`await` consistently. Avoid blocking calls in async contexts; offload CPU-bound work if needed.
- **Thin HTTP layer:** route handlers validate/coerce with Pydantic, call services/use cases, map results to response models. Keep SQL and broker details out of routers.
- **Explicit configuration:** use `pydantic-settings` (or existing `AppSettings` / config models) for env-based config; do not scatter `os.environ` reads.
- **Typing:** mypy is strict (`disallow_untyped_defs`, etc.); new code should type-check. Use Pydantic models for external shapes, not untyped dicts, at system boundaries.

## FastAPI + Pydantic v2

- Use Pydantic v2 APIs: `model_validate`, `model_dump`, `field_validator`, `model_config = ConfigDict(...)`. Avoid v1 patterns (`parse_obj`, `dict()`, `@validator`, `class Config:`).
- Prefer dedicated **request/response** models (or read-only DTOs) rather than exposing ORM objects directly from routes.
- For partial updates, use appropriate model variants or `model_fields_set`-aware logic; do not rely on deprecated mutation patterns.
- Leverage FastAPI’s dependency injection for request-scoped resources (DB session, broker, settings). Align with Dishka if the app wires providers through it.

## SQLAlchemy 2.0 (async)

- Use **2.0 style**: `select()`, `session.execute()`, mapped classes with `Mapped` / `mapped_column`, relationships with modern typing.
- Create sessions with an **async engine** and **`async_sessionmaker`**. Use `AsyncSession` only; do not mix sync `Session` in async request paths.
- Prefer **`session.scalars()` / `scalar_one()` / `scalar_one_or_none()`** for clarity; handle “not found” explicitly for APIs.
- Transactions: use session context managers or explicit `commit`/`rollback` patterns consistent with the rest of the codebase; avoid implicit autocommit assumptions across layers.
- **N+1:** use `selectinload` / `joinedload` (or views) where lists are returned; document intentional lazy loads if any.

## PostgreSQL

- Migrations are the source of truth for schema changes—see Alembic below.
- Connection URLs and pool settings belong in settings, not hard-coded. Secrets must not be logged (use `SecretStr` or redaction).
- Use PostgreSQL-appropriate types and constraints in models; prefer UUID/identity strategies already used in the project.

## RabbitMQ (FastStream)

- Define **clear message schemas** (Pydantic models) for published and consumed payloads.
- Keep consumers **idempotent** where possible; assume at-least-once delivery unless configured otherwise.
- Handle retries, DLQ, and connection failures according to project conventions (once established); do not swallow errors silently.
- Separate **broker connection lifecycle** from FastAPI app lifespan if both run in one process, or document multi-process layout in compose.

## Alembic

- **Every schema change** gets a migration; avoid manual-only DDL in shared environments.
- Generate revisions against the **current** metadata/models; review autogenerate output before committing.
- Migrations should be **offline-safe** and **reversible** when practical (`upgrade` / `downgrade`).
- For async SQLAlchemy, follow the project’s chosen Alembic pattern (sync migration env calling into async engine, or documented sync URL for migrations only)—stay consistent with existing `alembic/` setup.

## Docker + docker-compose

- Services (API, workers, Postgres, RabbitMQ) should start with **`docker compose up`** (or the repo’s documented command) without extra manual steps beyond env files.
- Use **healthchecks** and **depends_on** with condition where appropriate so the API does not connect before Postgres/RabbitMQ are ready.
- Keep **images minimal** and **multi-stage** builds if the project uses them; pin base image digests or tags per team policy.
- Document required **environment variables** and **ports** in compose comments or `.env.example` when such files exist.

## Quality bar

- Run **Ruff** and **mypy** on touched code; fix new issues in modified files.
- Add or update **tests** when behavior changes (`tests/` layout).
- Single quotes and line length follow `pyproject.toml` Ruff settings unless explicitly overridden.

## What not to do

- Do not introduce sync database access on the async app path.
- Do not add Pydantic v1-only constructs or FastAPI examples that assume v1.
- Do not commit secrets, real connection strings, or production credentials.

When in doubt, match patterns in `src/domain/` and existing tests, then extend them rather than introducing a parallel style.
