import platform
import re
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime

from agent.collectors.base_collector import BaseCollector
from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.event_models import SessionChangedPayload
from agent.core.events import (
    SCREEN_LOCK,
    SCREEN_UNLOCK,
    SYSTEM_SLEEP,
    SYSTEM_WAKE,
    USER_LOGIN,
    USER_LOGOUT,
)
from agent.utils.logger import get_logger

logger = get_logger(__name__)

LOGIN_WINDOW_USER = "loginwindow"
WAKE_GAP_MULTIPLIER = 3.0
MIN_WAKE_GAP_SECONDS = 10.0


@dataclass(frozen=True)
class SessionSnapshot:
    """Observed macOS session state from a single poll cycle."""

    logged_in: bool
    username: str | None
    screen_locked: bool
    system_awake: bool
    timestamp: datetime


class SessionCollector(BaseCollector):
    """Polls macOS session state and publishes lifecycle transition events."""

    def __init__(
        self,
        event_bus: EventBus,
        poll_interval_seconds: float = 2.0,
    ) -> None:
        self._event_bus = event_bus
        self._poll_interval_seconds = poll_interval_seconds
        self._running = False
        self._last_snapshot: SessionSnapshot | None = None
        self._last_poll_monotonic: float | None = None

    def start(self) -> None:
        """Continuously poll for session changes until stopped."""
        self._running = True
        logger.info(
            "Session collector started (interval=%ss)",
            self._poll_interval_seconds,
        )
        while self._running:
            self.collect()
            time.sleep(self._poll_interval_seconds)

    def stop(self) -> None:
        """Signal the polling loop to exit."""
        self._running = False

    def collect(self) -> None:
        """Read session state and publish events for detected transitions."""
        now_monotonic = time.monotonic()
        snapshot = self._collect_session_snapshot()
        if snapshot is None:
            return

        if self._last_snapshot is None:
            self._last_snapshot = snapshot
            self._last_poll_monotonic = now_monotonic
            return

        self._publish_wake_after_gap(now_monotonic, snapshot)
        self._publish_session_transitions(self._last_snapshot, snapshot)
        self._last_snapshot = snapshot
        self._last_poll_monotonic = now_monotonic

    def _collect_session_snapshot(self) -> SessionSnapshot | None:
        if platform.system() != "Darwin":
            return None

        username = _get_console_user()
        screen_locked = _is_screen_locked()
        system_awake = _is_system_awake()

        if screen_locked is None or system_awake is None:
            return None

        logged_in = username is not None
        return SessionSnapshot(
            logged_in=logged_in,
            username=username,
            screen_locked=screen_locked,
            system_awake=system_awake,
            timestamp=datetime.now(),
        )

    def _publish_wake_after_gap(
        self,
        now_monotonic: float,
        snapshot: SessionSnapshot,
    ) -> None:
        if self._last_poll_monotonic is None or self._last_snapshot is None:
            return

        gap = now_monotonic - self._last_poll_monotonic
        wake_threshold = max(
            self._poll_interval_seconds * WAKE_GAP_MULTIPLIER,
            MIN_WAKE_GAP_SECONDS,
        )
        if gap < wake_threshold:
            return

        if not self._last_snapshot.system_awake:
            return

        self._publish_event(
            SYSTEM_SLEEP,
            SessionChangedPayload(username=self._last_snapshot.username),
            self._last_snapshot.timestamp,
        )
        if snapshot.system_awake:
            self._publish_event(
                SYSTEM_WAKE,
                SessionChangedPayload(username=snapshot.username),
                snapshot.timestamp,
            )

    def _publish_session_transitions(
        self,
        previous: SessionSnapshot,
        current: SessionSnapshot,
    ) -> None:
        if previous.logged_in != current.logged_in:
            if current.logged_in:
                self._publish_event(
                    USER_LOGIN,
                    SessionChangedPayload(username=current.username),
                    current.timestamp,
                )
            else:
                self._publish_event(
                    USER_LOGOUT,
                    SessionChangedPayload(username=previous.username),
                    current.timestamp,
                )

        if previous.screen_locked != current.screen_locked:
            if current.screen_locked:
                self._publish_event(
                    SCREEN_LOCK,
                    SessionChangedPayload(username=current.username),
                    current.timestamp,
                )
            else:
                self._publish_event(
                    SCREEN_UNLOCK,
                    SessionChangedPayload(username=current.username),
                    current.timestamp,
                )

        if previous.system_awake != current.system_awake:
            if current.system_awake:
                self._publish_event(
                    SYSTEM_WAKE,
                    SessionChangedPayload(username=current.username),
                    current.timestamp,
                )
            else:
                self._publish_event(
                    SYSTEM_SLEEP,
                    SessionChangedPayload(username=current.username),
                    current.timestamp,
                )

    def _publish_event(
        self,
        event_type: str,
        payload: SessionChangedPayload,
        timestamp: datetime,
    ) -> None:
        event = Event(
            event_type=event_type,
            timestamp=timestamp,
            payload=payload,
        )
        logger.info(
            "Session event: %s user=%s",
            event_type,
            payload.username or "(no user)",
        )
        self._event_bus.publish(event)


def _get_console_user() -> str | None:
    output = _run_command(["scutil"], input_text="show State:/Users/ConsoleUser\n")
    if output is None:
        return None

    username: str | None = None
    for line in output.splitlines():
        if "Name" not in line or ":" not in line:
            continue
        username = line.split(":", 1)[1].strip()
        break

    if not username or username == LOGIN_WINDOW_USER:
        return None

    return username


def _is_screen_locked() -> bool | None:
    output = _run_command(["ioreg", "-n", "Root", "-d1", "-r"])
    if output is None:
        return None

    match = re.search(r'"CGSSessionScreenIsLocked"\s*=\s*(Yes|No)', output)
    if match is None:
        return None

    return match.group(1) == "Yes"


def _is_system_awake() -> bool | None:
    output = _run_command(["ioreg", "-n", "IOPMrootDomain", "-r", "-d", "1"])
    if output is None:
        return None

    match = re.search(r'"DevicePowerState"\s*=\s*(\d+)', output)
    if match is None:
        return True

    return int(match.group(1)) == 0


def _run_command(
    command: list[str],
    input_text: str | None = None,
) -> str | None:
    if platform.system() != "Darwin":
        return None

    try:
        result = subprocess.run(
            command,
            input=input_text,
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        logger.debug("Command failed (%s): %s", command[0], exc)
        return None

    if result.returncode != 0:
        logger.debug("Command error (%s): %s", command[0], result.stderr.strip())
        return None

    output = result.stdout.strip()
    return output if output else ""
