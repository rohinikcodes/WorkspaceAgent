from datetime import datetime

from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.event_models import (
    ApplicationChangedPayload,
    BrowserChangedPayload,
    SessionChangedPayload,
)
from agent.core.events import (
    APPLICATION_CHANGED,
    BROWSER_CHANGED,
    SCREEN_LOCK,
    SCREEN_UNLOCK,
    SYSTEM_SLEEP,
    SYSTEM_WAKE,
    USER_LOGIN,
    USER_LOGOUT,
)
from agent.models.activity import Activity
from agent.repositories.activity_repository import ActivityRepository
from agent.utils.logger import get_logger

logger = get_logger(__name__)

SESSION_EVENT_TYPES = (
    USER_LOGIN,
    USER_LOGOUT,
    SCREEN_LOCK,
    SCREEN_UNLOCK,
    SYSTEM_SLEEP,
    SYSTEM_WAKE,
)


class ActivityService:
    """Handles application-change events and records activity."""

    def __init__(
        self,
        event_bus: EventBus,
        activity_repository: ActivityRepository,
    ) -> None:
        self._event_bus = event_bus
        self._activity_repository = activity_repository

    def register_handlers(self) -> None:
        """Subscribe to activity-related events on the bus."""
        self._event_bus.subscribe(APPLICATION_CHANGED, self._on_application_changed)
        self._event_bus.subscribe(BROWSER_CHANGED, self._on_browser_changed)
        for event_type in SESSION_EVENT_TYPES:
            self._event_bus.subscribe(event_type, self._on_session_changed)

    def _on_application_changed(self, event: Event) -> None:
        if not isinstance(event.payload, ApplicationChangedPayload):
            logger.warning("Ignoring APPLICATION_CHANGED with unexpected payload")
            return

        activity = self.create_activity(
            application_name=event.payload.application_name,
            window_title=event.payload.window_title,
            timestamp=event.timestamp,
        )
        self._record_activity(activity)

    def _on_browser_changed(self, event: Event) -> None:
        if not isinstance(event.payload, BrowserChangedPayload):
            logger.warning("Ignoring BROWSER_CHANGED with unexpected payload")
            return

        logger.info(
            "Browser event: browser=%s window=%s tab=%s url=%s incognito=%s at=%s",
            event.payload.browser_name,
            event.payload.window_title or "(no window title)",
            event.payload.tab_title or "(no tab title)",
            event.payload.url or "(no url)",
            event.payload.incognito_detected,
            event.timestamp.isoformat(),
        )

    def _on_session_changed(self, event: Event) -> None:
        if not isinstance(event.payload, SessionChangedPayload):
            logger.warning("Ignoring %s with unexpected payload", event.event_type)
            return

        logger.info(
            "Session event: type=%s user=%s at=%s",
            event.event_type,
            event.payload.username or "(no user)",
            event.timestamp.isoformat(),
        )

    def create_activity(
        self,
        application_name: str,
        window_title: str = "",
        timestamp: datetime | None = None,
    ) -> Activity:
        """Build an Activity model from collected application data."""
        return Activity(
            application_name=application_name,
            window_title=window_title,
            timestamp=timestamp or datetime.now(),
        )

    def _record_activity(self, activity: Activity) -> None:
        self._activity_repository.save(activity)
        logger.info(
            "Activity recorded: app=%s title=%s at=%s",
            activity.application_name,
            activity.window_title or "(no title)",
            activity.timestamp.isoformat(),
        )
