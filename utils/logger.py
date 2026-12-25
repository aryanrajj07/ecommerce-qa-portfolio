"""Structured logger utility writing to both console and rotating log file."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from config.settings import SETTINGS


def get_logger(name: str = "qa_framework") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    SETTINGS.logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = SETTINGS.logs_dir / f"test_run_{datetime.now(timezone.utc):%Y%m%d}.log"

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)
    logger.addHandler(file_handler)

    return logger
