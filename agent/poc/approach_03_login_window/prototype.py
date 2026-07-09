"""
POC 3 — Switch back to login window without full logout.

Session suspend keeps user space loaded but presents authentication UI.
"""

from __future__ import annotations

import argparse

from agent.poc.poc_utils import CommandProbe, parse_dry_run_flag, require_confirmation, run_probe

APPROACH = "approach_03_login_window"

PROBES = [
    CommandProbe(
        name="cgsession_suspend_loginwindow",
        command=[
            "/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession",
            "-suspend",
        ],
        description="Classic 'switch to loginwindow' suspend",
    ),
    CommandProbe(
        name="shortcut_lock_to_loginwindow",
        command=[
            "osascript",
            "-e",
            'tell application "System Events" to key code 12 using {control down, command down}',
        ],
        description="Lock screen presents loginwindow auth UI",
    ),
    CommandProbe(
        name="fast_user_switching_check",
        command=[
            "defaults",
            "read",
            "/Library/Preferences/.GlobalPreferences",
            "MultipleSessionEnabled",
        ],
        description="Read whether fast user switching is enabled (intel on bypass risk)",
    ),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="POC: return to login window")
    parser.add_argument("--dry-run", "-n", action="store_true")
    args = parser.parse_args(argv)
    dry_run = args.dry_run or parse_dry_run_flag(argv or [])

    print("=" * 60)
    print("POC 3 — Switch to login window (session suspend)")
    print("=" * 60)

    require_confirmation(not dry_run, APPROACH)

    for probe in PROBES:
        run_probe(probe, dry_run=dry_run)

    print("\nSee README.md for support matrix, permissions, and recommendation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
