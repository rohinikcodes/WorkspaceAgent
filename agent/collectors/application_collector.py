import time
from datetime import datetime

from agent.collectors.base_collector import BaseCollector
from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.event_models import ApplicationChangedPayload
from agent.core.events import APPLICATION_CHANGED
from agent.utils.logger import get_logger
from agent.utils.macos import FrontmostApplication, get_frontmost_application

logger = get_logger(__name__)


class ApplicationCollector(BaseCollector):
    """Polls the frontmost application and publishes change events."""

    def __init__(
        self,
        event_bus: EventBus,
        poll_interval_seconds: float = 2.0,
    ) -> None:
        self._event_bus = event_bus
        self._poll_interval_seconds = poll_interval_seconds
        self._running = False
        self._last_snapshot: FrontmostApplication | None = None

    def start(self) -> None:
        """Continuously poll for application changes until stopped."""
        self._running = True
        logger.info(
            "Application collector started (interval=%ss)",
            self._poll_interval_seconds,
        )
        while self._running:
            self.collect()
            time.sleep(self._poll_interval_seconds)

    def stop(self) -> None:
        """Signal the polling loop to exit."""
        self._running = False

    def collect(self) -> None:
        """Read the frontmost app and publish when it changes."""
        snapshot = get_frontmost_application()
        if snapshot is None:
            return

        if snapshot == self._last_snapshot:
            return

        self._last_snapshot = snapshot
        self._publish_application_changed(snapshot)

    def _publish_application_changed(self, snapshot: FrontmostApplication) -> None:
        payload = ApplicationChangedPayload(
            application_name=snapshot.name,
            window_title=snapshot.window_title,
        )
        event = Event(
            event_type=APPLICATION_CHANGED,
            timestamp=datetime.now(),
            payload=payload,
        )
        logger.info(
            "Application changed: %s | %s",
            snapshot.name,
            snapshot.window_title or "(no title)",
        )
        self._event_bus.publish(event)
