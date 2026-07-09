from typing import Any

from agent.models.activity import Activity
from agent.repositories.activity_repository import ActivityRepository
from agent.storage.activity_storage import ActivityStorage


class JsonActivityRepository(ActivityRepository):
    """Persist activities through a replaceable JSON storage backend."""

    def __init__(self, storage: ActivityStorage) -> None:
        self._storage = storage

    def save(self, activity: Activity) -> None:
        record = self._serialize(activity)
        self._storage.append_record(activity.timestamp.date(), record)

    def _serialize(self, activity: Activity) -> dict[str, Any]:
        return {
            "application_name": activity.application_name,
            "window_title": activity.window_title,
            "timestamp": activity.timestamp.isoformat(),
        }
