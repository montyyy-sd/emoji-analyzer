"""Structured logging and agent tracing utilities."""

import logging
import sys
import time
from contextlib import contextmanager
from typing import Generator

from app.core.config import get_settings

_settings = get_settings()

_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FMT = "%Y-%m-%d %H:%M:%S"


def _build_logger(name: str) -> logging.Logger:
    log = logging.getLogger(name)
    if not log.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(fmt=_FORMAT, datefmt=_DATE_FMT))
        log.addHandler(handler)
    log.setLevel(_settings.LOG_LEVEL)
    return log


logger = _build_logger("emotion_analyser")


@contextmanager
def trace_agent(agent_name: str) -> Generator[None, None, None]:
    """Context manager that logs agent start/finish with latency in ms."""
    start = time.perf_counter()
    logger.info("[%s] started", agent_name)
    try:
        yield
    except Exception:
        logger.exception("[%s] failed", agent_name)
        raise
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info("[%s] finished (%.1f ms)", agent_name, elapsed_ms)
