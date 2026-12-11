import logging

import structlog


def configure_logging(log_level: str, app_env: str) -> None:
    renderer = (
        structlog.dev.ConsoleRenderer()
        if app_env == "development"  # colored console output for dev
        else structlog.processors.JSONRenderer()  # json output for staging/prod
    )
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[log_level.upper()]
        ),
    )
