"""Admin portal in-memory snapshot for API status."""

from __future__ import annotations

import threading
from dataclasses import dataclass
from datetime import datetime
from typing import Any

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
    USER_LOGIN,
    USER_LOGOUT,
)


@dataclass
class ApplicationSnapshot:
    application_name: str
    window_title: str
    timestamp: datetime


@dataclass
class BrowserSnapshot:
    browser_name: str
    window_title: str
    tab_title: str
    url: str | None
    timestamp: datetime


class PortalSnapshotStore:
    """Tracks latest activity snapshots for the admin portal."""

    def __init__(self, event_bus: EventBus) -> None:
        self._event_bus = event_bus
        self._lock = threading.Lock()
        self._current_user: str | None = None
        self._last_application: ApplicationSnapshot | None = None
        self._last_browser: BrowserSnapshot | None = None

    def register_handlers(self) -> None:
        self._event_bus.subscribe(APPLICATION_CHANGED, self._on_application_changed)
        self._event_bus.subscribe(BROWSER_CHANGED, self._on_browser_changed)
        self._event_bus.subscribe(USER_LOGIN, self._on_user_login)
        self._event_bus.subscribe(USER_LOGOUT, self._on_user_logout)

    def get_status_payload(self, access_state: str) -> dict[str, Any]:
        with self._lock:
            return {
                "access_state": access_state,
                "current_user": self._current_user,
                "last_application": self._serialize_application(self._last_application),
                "last_browser": self._serialize_browser(self._last_browser),
            }

    def _on_application_changed(self, event: Event) -> None:
        if not isinstance(event.payload, ApplicationChangedPayload):
            return
        snapshot = ApplicationSnapshot(
            application_name=event.payload.application_name,
            window_title=event.payload.window_title,
            timestamp=event.timestamp,
        )
        with self._lock:
            self._last_application = snapshot

    def _on_browser_changed(self, event: Event) -> None:
        if not isinstance(event.payload, BrowserChangedPayload):
            return
        snapshot = BrowserSnapshot(
            browser_name=event.payload.browser_name,
            window_title=event.payload.window_title,
            tab_title=event.payload.tab_title,
            url=event.payload.url,
            timestamp=event.timestamp,
        )
        with self._lock:
            self._last_browser = snapshot

    def _on_user_login(self, event: Event) -> None:
        if not isinstance(event.payload, SessionChangedPayload):
            return
        with self._lock:
            self._current_user = event.payload.username

    def _on_user_logout(self, event: Event) -> None:
        del event
        with self._lock:
            self._current_user = None

    def _serialize_application(
        self,
        snapshot: ApplicationSnapshot | None,
    ) -> dict[str, Any] | None:
        if snapshot is None:
            return None
        return {
            "application_name": snapshot.application_name,
            "window_title": snapshot.window_title,
            "timestamp": snapshot.timestamp.isoformat(),
        }

    def _serialize_browser(self, snapshot: BrowserSnapshot | None) -> dict[str, Any] | None:
        if snapshot is None:
            return None
        return {
            "browser_name": snapshot.browser_name,
            "window_title": snapshot.window_title,
            "tab_title": snapshot.tab_title,
            "url": snapshot.url,
            "timestamp": snapshot.timestamp.isoformat(),
        }
