"""Helpers: safe filenames, logging setup."""

from __future__ import annotations

import logging
import re
import sys
from pathlib import Path


_UNSAFE_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def safe_filename(value: str, max_len: int = 120) -> str:
    """Make a string safe for use as a filename across OSes."""
    if not value:
        return "untitled"
    cleaned = _UNSAFE_CHARS.sub("_", str(value))
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    cleaned = cleaned.replace('"', "").replace("'", "")
    return cleaned[:max_len] or "untitled"


def setup_logging(verbose: bool = False, log_file: Path | None = None) -> logging.Logger:
    """Configure root logger with console + optional file handler."""
    level = logging.DEBUG if verbose else logging.INFO
    logger = logging.getLogger("docpack")
    logger.setLevel(level)
    logger.handlers.clear()

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(fmt)
    console.setLevel(level)
    logger.addHandler(console)

    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setFormatter(fmt)
        fh.setLevel(logging.DEBUG)
        logger.addHandler(fh)

    logger.propagate = False
    return logger
