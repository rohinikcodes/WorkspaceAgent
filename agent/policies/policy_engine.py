from datetime import datetime

from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.event_models import AccessStateChangedPayload, PolicyDecisionPayload
from agent.core.events import (
    ACCESS_APPROVED,
    ACCESS_BLOCKED,
    APPLICATION_CHANGED,
    BROWSER_CHANGED,
    POLICY_ALLOW,
    POLICY_DENY,
    POLICY_WARNING,
    SCREEN_LOCK,
    SCREEN_UNLOCK,
    SYSTEM_SLEEP,
    SYSTEM_WAKE,
    USER_LOGIN,
    USER_LOGOUT,
)
from agent.policies.base_policy import BasePolicy, PolicyDecision
from agent.utils.logger import get_logger

logger = get_logger(__name__)

MONITORED_EVENT_TYPES = (
    APPLICATION_CHANGED,
    BROWSER_CHANGED,
    USER_LOGIN,
    USER_LOGOUT,
    SCREEN_LOCK,
    SCREEN_UNLOCK,
    SYSTEM_SLEEP,
    SYSTEM_WAKE,
)

_DECISION_EVENT_MAP = {
    PolicyDecision.ALLOW: POLICY_ALLOW,
    PolicyDecision.DENY: POLICY_DENY,
    PolicyDecision.WARN: POLICY_WARNING,
}


class PolicyEngine:
    """Evaluates registered policies against bus events and publishes decisions."""

    def __init__(
        self,
        event_bus: EventBus,
        policies: list[BasePolicy] | None = None,
    ) -> None:
        self._event_bus = event_bus
        self._policies: list[BasePolicy] = list(policies or [])

    def register_policy(self, policy: BasePolicy, index: int | None = None) -> None:
        """Register a policy; optional index controls evaluation order."""
        if index is None:
            self._policies.append(policy)
            return
        self._policies.insert(index, policy)

    def set_policies(self, policies: list[BasePolicy]) -> None:
        """Replace the ordered policy list used during evaluation."""
        self._policies = list(policies)

    def get_policies(self) -> list[BasePolicy]:
        """Return policies in evaluation order."""
        return list(self._policies)

    def register_handlers(self) -> None:
        """Subscribe to monitored events on the bus."""
        for event_type in MONITORED_EVENT_TYPES:
            self._event_bus.subscribe(event_type, self._on_event)
        self._event_bus.subscribe(ACCESS_APPROVED, self._on_access_state_changed)
        self._event_bus.subscribe(ACCESS_BLOCKED, self._on_access_state_changed)

    def _on_access_state_changed(self, event: Event) -> None:
        if not isinstance(event.payload, AccessStateChangedPayload):
            logger.warning("Ignoring %s with unexpected payload", event.event_type)
            return

        logger.info(
            "Access state event: type=%s previous=%s current=%s at=%s",
            event.event_type,
            event.payload.previous_state,
            event.payload.current_state,
            event.payload.timestamp.isoformat(),
        )

    def _on_event(self, event: Event) -> None:
        for policy in self._policies:
            if not policy.handles(event):
                continue

            decision = policy.evaluate(event)
            if decision == PolicyDecision.IGNORE:
                continue

            self._publish_decision(policy, event, decision)

    def _publish_decision(
        self,
        policy: BasePolicy,
        source_event: Event,
        decision: PolicyDecision,
    ) -> None:
        event_type = _DECISION_EVENT_MAP[decision]
        payload = PolicyDecisionPayload(
            policy_name=policy.name,
            decision=decision.value,
            source_event_type=source_event.event_type,
            source_timestamp=source_event.timestamp,
        )
        decision_event = Event(
            event_type=event_type,
            timestamp=datetime.now(),
            payload=payload,
        )
        logger.info(
            "Policy decision: policy=%s decision=%s source=%s",
            policy.name,
            decision.value,
            source_event.event_type,
        )
        self._event_bus.publish(decision_event)
