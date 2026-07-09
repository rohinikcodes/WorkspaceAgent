from abc import ABC, abstractmethod
from typing import Any


class BaseCommand(ABC):
    """Abstract command executed by a platform adapter."""

    @abstractmethod
    def execute(self, adapter: Any) -> None:
        """Execute this command using the provided adapter."""


class UnlockAccessCommand(BaseCommand):
    """Command to unlock managed account access."""

    def execute(self, adapter: Any) -> None:
        adapter.unlock()


class LockAccessCommand(BaseCommand):
    """Command to lock managed account access."""

    def execute(self, adapter: Any) -> None:
        adapter.lock()
