import threading
from datetime import datetime

from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.event_models import AccessStateChangedPayload
from agent.core.events import ACCESS_APPROVED, ACCESS_BLOCKED
from agent.state.access_state import AccessState
from agent.utils.logger import get_logger

logger = get_logger(__name__)


class AccessStateManager:
    """Thread-safe manager for the global access state."""

    def __init__(
        self,
        event_bus: EventBus,
        initial_state: AccessState = AccessState.BLOCKED,
    ) -> None:
        self._event_bus = event_bus
        self._lock = threading.Lock()
        self._state = initial_state

    def approve(self) -> AccessState:
        """Transition to APPROVED and publish when the state changes."""
        return self._transition_to(AccessState.APPROVED)

    def block(self) -> AccessState:
        """Transition to BLOCKED and publish when the state changes."""
        return self._transition_to(AccessState.BLOCKED)

    def toggle(self) -> AccessState:
        """Flip between APPROVED and BLOCKED."""
        with self._lock:
            target_state = (
                AccessState.BLOCKED
                if self._state == AccessState.APPROVED
                else AccessState.APPROVED
            )
        return self._transition_to(target_state)

    def get_state(self) -> AccessState:
        """Return the current access state."""
        with self._lock:
            return self._state

    def is_approved(self) -> bool:
        """Return whether access is currently approved."""
        with self._lock:
            return self._state == AccessState.APPROVED

    def _transition_to(self, new_state: AccessState) -> AccessState:
        with self._lock:
            if self._state == new_state:
                logger.info("State unchanged: %s", new_state.value)
                return self._state

            previous_state = self._state
            self._state = new_state
            timestamp = datetime.now()
            payload = AccessStateChangedPayload(
                previous_state=previous_state.value,
                current_state=new_state.value,
                timestamp=timestamp,
            )

        if new_state == AccessState.APPROVED:
            logger.info("Access approved")
            event_type = ACCESS_APPROVED
        else:
            logger.info("Access blocked")
            event_type = ACCESS_BLOCKED

        self._event_bus.publish(
            Event(
                event_type=event_type,
                timestamp=timestamp,
                payload=payload,
            )
        )
        return new_state
