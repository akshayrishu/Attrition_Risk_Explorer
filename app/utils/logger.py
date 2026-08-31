"""
app/utils/logger.py
Structured application logger.
Format: TIMESTAMP | LEVEL | message
"""
import logging
import sys
from datetime import datetime


class PipeLogger(logging.Formatter):
    """Custom formatter: TIMESTAMP | LEVEL | message"""

    def format(self, record: logging.LogRecord) -> str:
        from datetime import timezone
        ts = datetime.fromtimestamp(record.created, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return f"{ts} | {record.levelname:8s} | {record.getMessage()}"


def get_logger(name: str = "enterprise_hr_ai") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # Already configured

    logger.setLevel(logging.DEBUG)

    # Console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(PipeLogger())
    logger.addHandler(handler)

    return logger


# Module-level default logger
logger = get_logger()
