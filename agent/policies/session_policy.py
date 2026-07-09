from agent.core.event import Event
from agent.core.events import (
    SCREEN_LOCK,
    SCREEN_UNLOCK,
    SYSTEM_SLEEP,
    SYSTEM_WAKE,
    USER_LOGIN,
    USER_LOGOUT,
)
from agent.policies.base_policy import BasePolicy, PolicyDecision

SESSION_EVENT_TYPES = frozenset(
    {
        USER_LOGIN,
        USER_LOGOUT,
        SCREEN_LOCK,
        SCREEN_UNLOCK,
        SYSTEM_SLEEP,
        SYSTEM_WAKE,
    }
)


class SessionPolicy(BasePolicy):
    """Session-scoped policy placeholder for future business rules."""

    @property
    def name(self) -> str:
        return "session_policy"

    def handles(self, event: Event) -> bool:
        return event.event_type in SESSION_EVENT_TYPES

    def evaluate(self, event: Event) -> PolicyDecision:
        del event
        return PolicyDecision.IGNORE
