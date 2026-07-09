import threading
import unittest
from datetime import datetime

from agent.core.event import Event
from agent.core.event_bus import EventBus
from agent.core.event_models import AccessStateChangedPayload
from agent.core.events import ACCESS_APPROVED, ACCESS_BLOCKED
from agent.state.access_state import AccessState
from agent.state.access_state_manager import AccessStateManager


class AccessStateManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.event_bus = EventBus()
        self.manager = AccessStateManager(self.event_bus)
        self.published_events: list[Event] = []
        self.event_bus.subscribe(ACCESS_APPROVED, self._capture_event)
        self.event_bus.subscribe(ACCESS_BLOCKED, self._capture_event)

    def _capture_event(self, event: Event) -> None:
        self.published_events.append(event)

    def test_initial_state_is_blocked(self) -> None:
        self.assertEqual(self.manager.get_state(), AccessState.BLOCKED)
        self.assertFalse(self.manager.is_approved())
        self.assertEqual(self.published_events, [])

    def test_approve_transitions_to_approved(self) -> None:
        state = self.manager.approve()

        self.assertEqual(state, AccessState.APPROVED)
        self.assertTrue(self.manager.is_approved())
        self.assertEqual(len(self.published_events), 1)
        self.assertEqual(self.published_events[0].event_type, ACCESS_APPROVED)

        payload = self.published_events[0].payload
        self.assertIsInstance(payload, AccessStateChangedPayload)
        self.assertEqual(payload.previous_state, AccessState.BLOCKED.value)
        self.assertEqual(payload.current_state, AccessState.APPROVED.value)
        self.assertIsInstance(payload.timestamp, datetime)

    def test_block_transitions_to_blocked(self) -> None:
        self.manager.approve()
        self.published_events.clear()

        state = self.manager.block()

        self.assertEqual(state, AccessState.BLOCKED)
        self.assertFalse(self.manager.is_approved())
        self.assertEqual(len(self.published_events), 1)
        self.assertEqual(self.published_events[0].event_type, ACCESS_BLOCKED)

        payload = self.published_events[0].payload
        self.assertEqual(payload.previous_state, AccessState.APPROVED.value)
        self.assertEqual(payload.current_state, AccessState.BLOCKED.value)

    def test_toggle_switches_state(self) -> None:
        self.assertEqual(self.manager.toggle(), AccessState.APPROVED)
        self.assertEqual(self.manager.toggle(), AccessState.BLOCKED)
        self.assertEqual(len(self.published_events), 2)
        self.assertEqual(self.published_events[0].event_type, ACCESS_APPROVED)
        self.assertEqual(self.published_events[1].event_type, ACCESS_BLOCKED)

    def test_duplicate_approve_does_not_publish(self) -> None:
        self.manager.approve()
        self.published_events.clear()

        state = self.manager.approve()

        self.assertEqual(state, AccessState.APPROVED)
        self.assertEqual(self.published_events, [])

    def test_duplicate_block_does_not_publish(self) -> None:
        self.published_events.clear()

        state = self.manager.block()

        self.assertEqual(state, AccessState.BLOCKED)
        self.assertEqual(self.published_events, [])

    def test_thread_safety(self) -> None:
        barrier = threading.Barrier(10)
        errors: list[Exception] = []

        def worker() -> None:
            try:
                barrier.wait(timeout=5)
                for _ in range(100):
                    self.manager.toggle()
            except Exception as exc:
                errors.append(exc)

        threads = [threading.Thread(target=worker) for _ in range(10)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=10)

        self.assertEqual(errors, [])
        self.assertIn(self.manager.get_state(), {AccessState.BLOCKED, AccessState.APPROVED})


if __name__ == "__main__":
    unittest.main()
