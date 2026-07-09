from abc import ABC, abstractmethod

from agent.models.activity import Activity


class ActivityRepository(ABC):
    """Abstract persistence contract for activity records."""

    @abstractmethod
    def save(self, activity: Activity) -> None:
        """Persist a single activity record."""
