"""Shared helpers for macOS POC prototypes."""

from __future__ import annotations

import platform
import subprocess
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class CommandProbe:
    """Describes a shell command explored by a POC."""

    name: str
    command: list[str]
    description: str


def is_macos() -> bool:
    return platform.system() == "Darwin"


def run_probe(probe: CommandProbe, dry_run: bool) -> subprocess.CompletedProcess[str] | None:
    """Execute or print a command probe."""
    printable = " ".join(probe.command)
    print(f"\n[{probe.name}]")
    print(f"  Purpose : {probe.description}")
    print(f"  Command : {printable}")

    if dry_run:
        print("  Mode    : DRY-RUN (not executed)")
        return None

    if not is_macos():
        print("  Result  : SKIPPED (macOS only)")
        return None

    try:
        result = subprocess.run(
            probe.command,
            capture_output=True,
            text=True,
            check=False,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"  Result  : ERROR ({exc})")
        return None

    if result.stdout.strip():
        print(f"  stdout  : {result.stdout.strip()}")
    if result.stderr.strip():
        print(f"  stderr  : {result.stderr.strip()}")
    print(f"  exit    : {result.returncode}")
    return result


def parse_dry_run_flag(argv: list[str]) -> bool:
    return "--dry-run" in argv or "-n" in argv


def require_confirmation(live: bool, approach_name: str) -> None:
    if not live:
        return
    print(f"\nWARNING: {approach_name} will modify the active macOS session.")
    print("Press Ctrl+C within 5 seconds to abort...")
    import time

    time.sleep(5)
