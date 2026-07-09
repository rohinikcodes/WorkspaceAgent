import unittest
from unittest.mock import MagicMock, patch

from agent.adapters.macos_adapter import MacOSAdapter
from agent.commands.base_command import LockAccessCommand, UnlockAccessCommand
from agent.commands.command_dispatcher import CommandDispatcher


class CommandDispatcherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.macos_adapter = MagicMock(spec=MacOSAdapter)
        self.dispatcher = CommandDispatcher(self.macos_adapter)

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    def test_dispatch_unlock_calls_adapter_unlock(self, _system_mock) -> None:
        self.dispatcher.dispatch(UnlockAccessCommand())

        self.macos_adapter.unlock.assert_called_once_with()
        self.macos_adapter.lock.assert_not_called()

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    def test_dispatch_lock_calls_adapter_lock(self, _system_mock) -> None:
        self.dispatcher.dispatch(LockAccessCommand())

        self.macos_adapter.lock.assert_called_once_with()
        self.macos_adapter.unlock.assert_not_called()

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Darwin")
    def test_correct_adapter_selected_on_macos(self, _system_mock) -> None:
        adapter = self.dispatcher._select_adapter()

        self.assertIs(adapter, self.macos_adapter)

    @patch("agent.commands.command_dispatcher.platform.system", return_value="Windows")
    def test_no_adapter_on_unsupported_platform(self, _system_mock) -> None:
        self.dispatcher.dispatch(UnlockAccessCommand())

        self.macos_adapter.unlock.assert_not_called()
        self.macos_adapter.lock.assert_not_called()


if __name__ == "__main__":
    unittest.main()
