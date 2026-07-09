from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ApplicationChangedPayload:
    """Payload published when the frontmost application changes."""

    application_name: str
    window_title: str


@dataclass(frozen=True)
class BrowserChangedPayload:
    """Payload published when the active browser tab or window changes."""

    browser_name: str
    window_title: str
    tab_title: str
    url: str | None
    incognito_detected: bool | None


@dataclass(frozen=True)
class SessionChangedPayload:
    """Payload published for session lifecycle state transitions."""

    username: str | None


@dataclass(frozen=True)
class PolicyDecisionPayload:
    """Payload published when a policy produces a non-ignore decision."""

    policy_name: str
    decision: str
    source_event_type: str
    source_timestamp: datetime


@dataclass(frozen=True)
class AccessStateChangedPayload:
    """Payload published when access state transitions."""

    previous_state: str
    current_state: str
    timestamp: datetime
