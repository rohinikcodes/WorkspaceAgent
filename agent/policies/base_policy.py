from abc import ABC, abstractmethod
from enum import Enum

from agent.core.event import Event


class PolicyDecision(Enum):
    """Outcome of a single policy evaluation."""

    ALLOW = "ALLOW"
    DENY = "DENY"
    WARN = "WARN"
    IGNORE = "IGNORE"


class BasePolicy(ABC):
    """Pluggable policy contract evaluated by the policy engine."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique policy identifier used in decision events."""

    @abstractmethod
    def evaluate(self, event: Event) -> PolicyDecision:
        """Evaluate an incoming event and return a policy decision."""

    def handles(self, event: Event) -> bool:
        """Return whether this policy participates in evaluating the event."""
        return True
