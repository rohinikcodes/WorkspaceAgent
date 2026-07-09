from abc import ABC, abstractmethod


class BaseCollector(ABC):
    """Abstract base for OS-level data collectors."""

    @abstractmethod
    def collect(self) -> None:
        """Collect information from the operating system."""
