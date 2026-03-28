from functools import cache

import structlog
from dishka import AsyncContainer, Scope, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from src.common.di.providers.settings import SettingsProvider

logger: structlog.BoundLogger = structlog.get_logger(__name__)


@cache
def get_container() -> AsyncContainer:
    return make_async_container(
        FastapiProvider(),
        SettingsProvider(),
    )


async def warm_up_dependencies(container: AsyncContainer) -> None:
    for dependency, factory in container.registry.factories.items():
        if factory.scope is Scope.APP:
            logger.debug('Warming up dependency', dependency=dependency.type_hint)
            await container.get(dependency.type_hint)
