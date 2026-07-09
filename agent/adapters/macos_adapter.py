from agent.utils.logger import get_logger

logger = get_logger(__name__)


class MacOSAdapter:
    """macOS platform adapter for access control operations."""

    def lock(self) -> None:
        """Simulate locking access on macOS."""
        logger.info("macOS adapter lock")

    def unlock(self) -> None:
        """Simulate unlocking access on macOS."""
        logger.info("macOS adapter unlock")
