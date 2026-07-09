import logging
import sys


def setup_logging(level: int = logging.INFO) -> None:
    """Configure root logging for the agent process."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


def get_logger(name: str) -> logging.Logger:
    """Return a named logger for a module or class."""
    return logging.getLogger(name)
