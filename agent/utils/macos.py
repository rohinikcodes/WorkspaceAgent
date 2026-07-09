import platform
import subprocess
from dataclasses import dataclass

from agent.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class FrontmostApplication:
    """Snapshot of the currently focused macOS application."""

    name: str
    window_title: str


def get_frontmost_application() -> FrontmostApplication | None:
    """
    Read the frontmost application and window title from macOS.

    Returns None when not running on macOS or when collection fails.
    """
    if platform.system() != "Darwin":
        logger.warning("Frontmost application collection is only supported on macOS")
        return None

    app_name = _run_osascript(
        'tell application "System Events" to get name of first '
        "application process whose frontmost is true"
    )
    if not app_name:
        return None

    window_title = _run_osascript(
        'tell application "System Events" to get title of first window of '
        "(first application process whose frontmost is true)"
    )

    return FrontmostApplication(name=app_name, window_title=window_title or "")


def _run_osascript(script: str) -> str | None:
    """Execute an AppleScript snippet and return stripped stdout."""
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        logger.error("osascript execution failed: %s", exc)
        return None

    if result.returncode != 0:
        logger.error("osascript error: %s", result.stderr.strip())
        return None

    output = result.stdout.strip()
    return output if output else None
