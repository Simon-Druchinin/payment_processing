import logging

import uvicorn

from src.config import get_settings

if __name__ == '__main__':
    app_settings = get_settings()
    uvicorn.run(
        app='src.app:create_app',
        factory=True,
        reload=app_settings.web.autoreload,
        host=app_settings.web.host,
        port=app_settings.web.port,
        workers=app_settings.web.n_workers,
        log_config=None,
        server_header=False,
        date_header=False,
        proxy_headers=True,
        log_level=logging.DEBUG if app_settings.web.debug else logging.INFO,
    )
