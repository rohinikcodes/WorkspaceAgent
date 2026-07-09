import platform

from agent.commands.base_command import BaseCommand
from agent.adapters.macos_adapter import MacOSAdapter
from agent.utils.logger import get_logger

logger = get_logger(__name__)


class CommandDispatcher:
    """Routes commands to the correct platform adapter for execution."""

    def __init__(self, macos_adapter: MacOSAdapter) -> None:
        self._macos_adapter = macos_adapter

    def dispatch(self, command: BaseCommand) -> None:
        """Select an adapter and execute the given command."""
        adapter = self._select_adapter()
        if adapter is None:
            logger.warning(
                "No adapter available for command: %s",
                type(command).__name__,
            )
            return

        logger.info(
            "Dispatching command: %s via %s",
            type(command).__name__,
            type(adapter).__name__,
        )
        command.execute(adapter)
        logger.info("Command executed: %s", type(command).__name__)

    def _select_adapter(self) -> MacOSAdapter | None:
        if platform.system() == "Darwin":
            return self._macos_adapter
        return None
