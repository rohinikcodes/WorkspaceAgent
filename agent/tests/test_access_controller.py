import unittest
from unittest.mock import MagicMock, patch

from agent.adapters.macos_adapter import MacOSAdapter
from agent.commands.command_dispatcher import CommandDispatcher
from agent.controllers.access_controller import AccessController
from agent.core.event_bus import EventBus
from agent.state.access_state_manager import AccessStateManager


class AccessControllerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.event_bus = EventBus()
        self.macos_adapter = MagicMock(spec=MacOSAdapter)
        self.dispatcher = CommandDispatcher(self.macos_adapter)
        self.controller = AccessController(self.event_bus, self.dispatcher)
        self.manager = AccessStateManager(self.event_bus)
        self.controller.register_handlers()

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    def test_approve_triggers_unlock(self, _system_mock) -> None:
        self.manager.approve()

        self.macos_adapter.unlock.assert_called_once_with()

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    def test_block_triggers_lock(self, _system_mock) -> None:
        self.manager.approve()
        self.manager.block()

        self.macos_adapter.lock.assert_called_once_with()

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    def test_duplicate_approve_does_not_trigger_unlock_again(self, _system_mock) -> None:
        self.manager.approve()
        self.manager.approve()

        self.macos_adapter.unlock.assert_called_once_with()

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    def test_duplicate_block_does_not_trigger_lock_again(self, _system_mock) -> None:
        self.manager.block()

        self.macos_adapter.lock.assert_not_called()

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    @patch("agent.controllers.access_controller.logger")
    def test_unlock_logs_message(self, logger_mock, _system_mock) -> None:
        self.controller.unlock()

        logger_mock.info.assert_any_call("Unlocking managed account")

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    @patch("agent.controllers.access_controller.logger")
    def test_lock_logs_message(self, logger_mock, _system_mock) -> None:
        self.controller.lock()

        logger_mock.info.assert_any_call("Locking managed account")


if __name__ == "__main__":
    unittest.main()
