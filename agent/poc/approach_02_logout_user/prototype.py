"""
POC 2 — Log out the current user.

Explores graceful vs forced GUI session teardown.
"""

from __future__ import annotations

import argparse
import os

from agent.poc.poc_utils import CommandProbe, parse_dry_run_flag, require_confirmation, run_probe

APPROACH = "approach_02_logout_user"


def _probes() -> list[CommandProbe]:
    uid = str(os.getuid()) if hasattr(os, "getuid") else "501"
    return [
        CommandProbe(
            name="osascript_graceful_logout",
            command=["osascript", "-e", 'tell application "System Events" to log out'],
            description="Apple menu style logout (2-minute delay, apps may cancel)",
        ),
        CommandProbe(
            name="osascript_logout_with_timeout",
            command=[
                "osascript",
                "-e",
                "tell application \"System Events\" to log out with options "
                "{dialogTimeout:10, canCancel:false}",
            ],
            description="Logout with 10s dialog, non-cancellable",
        ),
        CommandProbe(
            name="launchctl_bootout_gui",
            command=["launchctl", "bootout", f"gui/{uid}"],
            description="Tear down GUI session (macOS 10.11+); faster, less graceful",
        ),
        CommandProbe(
            name="launchctl_reboot_logout",
            command=["launchctl", "reboot", "logout"],
            description="Fast logout without save prompts (data-loss risk)",
        ),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="POC: logout current macOS user")
    parser.add_argument("--dry-run", "-n", action="store_true")
    args = parser.parse_args(argv)
    dry_run = args.dry_run or parse_dry_run_flag(argv or [])

    print("=" * 60)
    print("POC 2 — Log out current user")
    print("=" * 60)

    require_confirmation(not dry_run, APPROACH)

    for probe in _probes():
        run_probe(probe, dry_run=dry_run)

    print("\nSee README.md for support matrix, permissions, and recommendation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
