import threading
from typing import TYPE_CHECKING

from agent.collectors.application_collector import ApplicationCollector
from agent.collectors.browser_collector import BrowserCollector
from agent.collectors.session_collector import SessionCollector
from agent.core.event_bus import EventBus
from agent.policies.policy_engine import PolicyEngine
from agent.policies.session_policy import SessionPolicy
from agent.repositories.json_activity_repository import JsonActivityRepository
from agent.services.activity_service import ActivityService
from agent.state.access_state_manager import AccessStateManager
from agent.storage.json_activity_storage import JsonActivityStorage
from agent.utils.logger import get_logger, setup_logging

if TYPE_CHECKING:
    from agent.controllers.access_controller import AccessController

logger = get_logger(__name__)


class AgentBootstrap:
    """Wire dependencies and start the agent runtime."""

    def __init__(self, poll_interval_seconds: float = 2.0) -> None:
        self._poll_interval_seconds = poll_interval_seconds
        self._event_bus = EventBus()
        activity_repository = JsonActivityRepository(JsonActivityStorage())
        self._activity_service = ActivityService(self._event_bus, activity_repository)
        self._application_collector = ApplicationCollector(
            event_bus=self._event_bus,
            poll_interval_seconds=self._poll_interval_seconds,
        )
        self._browser_collector = BrowserCollector(
            event_bus=self._event_bus,
            poll_interval_seconds=self._poll_interval_seconds,
        )
        self._session_collector = SessionCollector(
            event_bus=self._event_bus,
            poll_interval_seconds=self._poll_interval_seconds,
        )
        self._policy_engine = PolicyEngine(self._event_bus)
        self._policy_engine.register_policy(SessionPolicy())
        self._access_state_manager = AccessStateManager(self._event_bus)
        from agent.adapters.macos_adapter import MacOSAdapter
        from agent.commands.command_dispatcher import CommandDispatcher
        from agent.controllers.access_controller import AccessController

        command_dispatcher = CommandDispatcher(MacOSAdapter())
        self._access_controller = AccessController(self._event_bus, command_dispatcher)
        from portal.backend.api.portal_snapshot import PortalSnapshotStore
        from portal.backend.api.server import start_portal_server

        self._portal_snapshot = PortalSnapshotStore(self._event_bus)
        self._portal_snapshot.register_handlers()
        self._portal_thread = start_portal_server(
            self._access_state_manager,
            self._portal_snapshot,
        )

    @property
    def portal_snapshot(self):
        """Return the portal activity snapshot store."""
        return self._portal_snapshot

    @property
    def access_state_manager(self) -> AccessStateManager:
        """Return the shared access state manager instance."""
        return self._access_state_manager

    @property
    def access_controller(self) -> "AccessController":
        """Return the shared access controller instance."""
        return self._access_controller

    def run(self) -> None:
        """Start logging, register handlers, and begin collection."""
        setup_logging()
        logger.info("WorkspaceAgent starting")
        self._activity_service.register_handlers()
        self._policy_engine.register_handlers()
        self._access_controller.register_handlers()
        collectors = [
            self._application_collector,
            self._browser_collector,
            self._session_collector,
        ]
        threads = [
            threading.Thread(
                target=collector.start,
                daemon=True,
                name=collector.__class__.__name__,
            )
            for collector in collectors
        ]
        for thread in threads:
            thread.start()
        try:
            while any(thread.is_alive() for thread in threads):
                for thread in threads:
                    thread.join(timeout=0.5)
        except KeyboardInterrupt:
            logger.info("WorkspaceAgent stopped by user")
        finally:
            for collector in collectors:
                collector.stop()
