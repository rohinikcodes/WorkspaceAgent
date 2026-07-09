"""Portal API server startup."""

from __future__ import annotations

import threading

import uvicorn

from agent.state.access_state_manager import AccessStateManager
from portal.backend.api.app import create_app
from portal.backend.api.portal_snapshot import PortalSnapshotStore
from agent.utils.logger import get_logger

logger = get_logger(__name__)


def start_portal_server(
    access_state_manager: AccessStateManager,
    portal_snapshot: PortalSnapshotStore,
    host: str = "127.0.0.1",
    port: int = 8080,
) -> threading.Thread:
    """Start the admin portal in a background daemon thread."""
    app = create_app(access_state_manager, portal_snapshot)
    config = uvicorn.Config(app, host=host, port=port, log_level="info")
    server = uvicorn.Server(config)

    def _run() -> None:
        logger.info("Admin portal listening on http://%s:%s", host, port)
        server.run()

    thread = threading.Thread(target=_run, daemon=True, name="AdminPortal")
    thread.start()
    return thread
