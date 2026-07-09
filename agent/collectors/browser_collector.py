import platform
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime

from agent.collectors.base_collector import BaseCollector
from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.event_models import BrowserChangedPayload
from agent.core.events import BROWSER_CHANGED
from agent.utils.logger import get_logger
from agent.utils.macos import get_frontmost_application

logger = get_logger(__name__)

SUPPORTED_BROWSERS = frozenset(
    {
        "Google Chrome",
        "Safari",
        "Microsoft Edge",
        "Firefox",
    }
)


@dataclass(frozen=True)
class BrowserSnapshot:
    """Collected browser state from a single poll cycle."""

    browser_name: str
    window_title: str
    tab_title: str
    url: str | None
    incognito_detected: bool | None
    timestamp: datetime


class BrowserCollector(BaseCollector):
    """Polls supported browsers and publishes change events for active tabs."""

    def __init__(
        self,
        event_bus: EventBus,
        poll_interval_seconds: float = 2.0,
    ) -> None:
        self._event_bus = event_bus
        self._poll_interval_seconds = poll_interval_seconds
        self._running = False
        self._last_snapshot: BrowserSnapshot | None = None

    def start(self) -> None:
        """Continuously poll for browser changes until stopped."""
        self._running = True
        logger.info(
            "Browser collector started (interval=%ss)",
            self._poll_interval_seconds,
        )
        while self._running:
            self.collect()
            time.sleep(self._poll_interval_seconds)

    def stop(self) -> None:
        """Signal the polling loop to exit."""
        self._running = False

    def collect(self) -> None:
        """Read the active browser state and publish when it changes."""
        snapshot = self._collect_browser_snapshot()
        if snapshot is None:
            self._last_snapshot = None
            return

        if snapshot == self._last_snapshot:
            return

        self._last_snapshot = snapshot
        self._publish_browser_changed(snapshot)

    def _collect_browser_snapshot(self) -> BrowserSnapshot | None:
        frontmost = get_frontmost_application()
        if frontmost is None or frontmost.name not in SUPPORTED_BROWSERS:
            return None

        browser_state = _read_browser_state(frontmost.name)
        if browser_state is None:
            return None

        window_title, tab_title, url, incognito_detected = browser_state
        return BrowserSnapshot(
            browser_name=frontmost.name,
            window_title=window_title or frontmost.window_title,
            tab_title=tab_title,
            url=url,
            incognito_detected=incognito_detected,
            timestamp=datetime.now(),
        )

    def _publish_browser_changed(self, snapshot: BrowserSnapshot) -> None:
        payload = BrowserChangedPayload(
            browser_name=snapshot.browser_name,
            window_title=snapshot.window_title,
            tab_title=snapshot.tab_title,
            url=snapshot.url,
            incognito_detected=snapshot.incognito_detected,
        )
        event = Event(
            event_type=BROWSER_CHANGED,
            timestamp=snapshot.timestamp,
            payload=payload,
        )
        logger.info(
            "Browser changed: %s | %s | %s",
            snapshot.browser_name,
            snapshot.tab_title or "(no tab title)",
            snapshot.url or "(no url)",
        )
        self._event_bus.publish(event)


def _read_browser_state(
    browser_name: str,
) -> tuple[str, str, str | None, bool | None] | None:
    readers = {
        "Google Chrome": _read_chromium_browser_state,
        "Microsoft Edge": _read_chromium_browser_state,
        "Safari": _read_safari_browser_state,
        "Firefox": _read_firefox_browser_state,
    }
    reader = readers.get(browser_name)
    if reader is None:
        return None

    try:
        return reader(browser_name)
    except Exception as exc:
        logger.warning("Failed to read browser state for %s: %s", browser_name, exc)
        return None


def _read_chromium_browser_state(
    browser_name: str,
) -> tuple[str, str, str | None, bool | None] | None:
    script = f'''
        tell application "{browser_name}"
            if not running then return ""
            try
                tell front window
                    set windowTitle to name
                    set windowMode to mode
                    tell active tab
                        set tabTitle to title
                        set tabUrl to URL
                    end tell
                end tell
                return windowTitle & linefeed & tabTitle & linefeed & tabUrl & linefeed & windowMode
            on error
                return ""
            end try
        end tell
    '''
    raw = _run_osascript(script)
    if not raw:
        return None

    parts = raw.split("\n", 3)
    if len(parts) < 4:
        return None

    window_title, tab_title, url, window_mode = parts
    incognito = _parse_chromium_incognito(window_mode)
    return window_title, tab_title, url or None, incognito


def _read_safari_browser_state(
    browser_name: str,
) -> tuple[str, str, str | None, bool | None] | None:
    del browser_name
    script = '''
        tell application "Safari"
            if not running then return ""
            try
                tell front window
                    set windowTitle to name
                    tell current tab
                        set tabTitle to name
                        set tabUrl to URL
                    end tell
                end tell
                return windowTitle & linefeed & tabTitle & linefeed & tabUrl
            on error
                return ""
            end try
        end tell
    '''
    raw = _run_osascript(script)
    if not raw:
        return None

    parts = raw.split("\n", 2)
    if len(parts) < 3:
        return None

    window_title, tab_title, url = parts
    return window_title, tab_title, url or None, None


def _read_firefox_browser_state(
    browser_name: str,
) -> tuple[str, str, str | None, bool | None] | None:
    del browser_name
    script = '''
        tell application "Firefox"
            if not running then return ""
            try
                set windowTitle to name of front window
                return windowTitle & linefeed & windowTitle
            on error
                return ""
            end try
        end tell
    '''
    raw = _run_osascript(script)
    if not raw:
        return None

    parts = raw.split("\n", 1)
    if not parts:
        return None

    window_title = parts[0]
    tab_title = parts[1] if len(parts) > 1 else window_title
    return window_title, tab_title, None, None


def _parse_chromium_incognito(window_mode: str) -> bool | None:
    normalized = window_mode.strip().lower()
    if normalized in {"incognito", "inprivate"}:
        return True
    if normalized == "normal":
        return False
    return None


def _run_osascript(script: str) -> str | None:
    if platform.system() != "Darwin":
        return None

    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        logger.debug("osascript execution failed: %s", exc)
        return None

    if result.returncode != 0:
        logger.debug("osascript error: %s", result.stderr.strip())
        return None

    output = result.stdout.strip()
    return output if output else None
