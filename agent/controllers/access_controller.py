from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.events import ACCESS_APPROVED, ACCESS_BLOCKED
from agent.commands.base_command import LockAccessCommand, UnlockAccessCommand
from agent.commands.command_dispatcher import CommandDispatcher
from agent.utils.logger import get_logger

logger = get_logger(__name__)


class AccessController:
    """macOS access controller that reacts to access state events."""

    def __init__(
        self,
        event_bus: EventBus,
        command_dispatcher: CommandDispatcher,
    ) -> None:
        self._event_bus = event_bus
        self._command_dispatcher = command_dispatcher

    def register_handlers(self) -> None:
        """Subscribe to access state transition events."""
        self._event_bus.subscribe(ACCESS_APPROVED, self._on_access_approved)
        self._event_bus.subscribe(ACCESS_BLOCKED, self._on_access_blocked)

    def unlock(self) -> None:
        """Dispatch unlock command to the platform adapter."""
        logger.info("Unlocking managed account")
        self._command_dispatcher.dispatch(UnlockAccessCommand())

    def lock(self) -> None:
        """Dispatch lock command to the platform adapter."""
        logger.info("Locking managed account")
        self._command_dispatcher.dispatch(LockAccessCommand())

    def _on_access_approved(self, event: Event) -> None:
        del event
        self.unlock()

    def _on_access_blocked(self, event: Event) -> None:
        del event
        self.lock()
