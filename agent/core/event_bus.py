from collections import defaultdict
from typing import Callable

from agent.core.event import Event

EventHandler = Callable[[Event], None]


class EventBus:
    """In-process publish/subscribe bus for domain events."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """Register a handler for a specific event type."""
        self._subscribers[event_type].append(handler)

    def publish(self, event: Event) -> None:
        """Dispatch an event to all subscribers for its type."""
        for handler in self._subscribers.get(event.event_type, []):
            handler(event)
