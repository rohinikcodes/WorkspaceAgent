from abc import ABC, abstractmethod
from datetime import date
from typing import Any


class ActivityStorage(ABC):
    """Replaceable persistence backend for activity records."""

    @abstractmethod
    def append_record(self, record_date: date, record: dict[str, Any]) -> None:
        """Append a single activity record for the given date."""
