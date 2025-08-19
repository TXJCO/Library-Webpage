# logging_config.py
"""
Centralized logging setup for the app.

Creates a 'logs/' folder next to this file and configures:
- Console logging (INFO by default or LOG_LEVEL env)
- Rotating app log (logs/app.log)
- Rotating error-only log (logs/errors.log)

Usage:
    from logging_config import setup_logging
    logger = setup_logging("bookstore")
    logger.info("Hello")
"""

import logging
import logging.config
from pathlib import Path
import os

# Logs folder lives with the codebase (created if missing)
LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Default to INFO; override with env LOG_LEVEL=DEBUG|WARNING|ERROR
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

def setup_logging(app_logger_name: str = "bookstore") -> logging.Logger:
    """Configure logging (console + rotating files) and return the app logger."""
    config = {
        "version": 1,
        "disable_existing_loggers": False,
        # How log lines are formatted
        "formatters": {
            "standard": {
                "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
            }
        },
        # Where logs go: console + two files (all + errors)
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": LOG_LEVEL,
                "formatter": "standard",
            },
            "file_app": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": LOG_LEVEL,
                "formatter": "standard",
                "filename": str(LOG_DIR / "app.log"),
                "maxBytes": 1_000_000,   # ~1MB per file
                "backupCount": 5,        # keep last 5 files
                "encoding": "utf-8",
            },
            "file_errors": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "ERROR",
                "formatter": "standard",
                "filename": str(LOG_DIR / "errors.log"),
                "maxBytes": 1_000_000,
                "backupCount": 5,
                "encoding": "utf-8",
            },
        },
        # Project logger; blueprints can use children like "bookstore.auth"
        "loggers": {
            app_logger_name: {
                "handlers": ["console", "file_app", "file_errors"],
                "level": LOG_LEVEL,
                "propagate": False,
            }
        },
        # Root logger (optional): captures third-party/library logs if needed
        "root": {
            "handlers": ["console", "file_errors"],
            "level": LOG_LEVEL,
        },
    }
    logging.config.dictConfig(config)
    return logging.getLogger(app_logger_name)
