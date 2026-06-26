import logging
import logging.config
import os
import sys
from typing import Any, Dict


def setup_logging() -> None:
    """Configure application-wide logging with structured format."""
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    environment = os.getenv("ENVIRONMENT", "dev").lower()
    
    # Validate log level
    numeric_level = getattr(logging, log_level, None)
    if not isinstance(numeric_level, int):
        print(f"Invalid log level: {log_level}, using INFO", file=sys.stderr)
        numeric_level = logging.INFO
    
    # Configure logging format based on environment
    if environment == "production":
        # JSON format for production (easier to parse by log aggregators)
        log_format = '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s", "module": "%(module)s", "function": "%(funcName)s", "line": %(lineno)d}'
        date_format = "%Y-%m-%dT%H:%M:%S"
    else:
        # Human-readable format for development
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(module)s:%(funcName)s:%(lineno)d - %(message)s"
        date_format = "%Y-%m-%d %H:%M:%S"
    
    logging_config: Dict[str, Any] = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": log_format,
                "datefmt": date_format,
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": log_level,
                "formatter": "default",
                "stream": sys.stdout,
            }
        },
        "loggers": {
            "": {  # Root logger
                "level": log_level,
                "handlers": ["console"],
                "propagate": False,
            },
            "sqlalchemy.engine": {
                "level": "WARNING" if environment == "production" else "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn.access": {
                "level": "WARNING" if environment == "production" else "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
        }
    }
    
    try:
        logging.config.dictConfig(logging_config)
        logger = logging.getLogger(__name__)
        logger.info(f"Logging configured successfully for environment: {environment}")
    except Exception as e:
        print(f"Failed to configure logging: {e}", file=sys.stderr)
        # Fallback to basic config
        logging.basicConfig(
            level=numeric_level,
            format=log_format,
            datefmt=date_format,
        )


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)