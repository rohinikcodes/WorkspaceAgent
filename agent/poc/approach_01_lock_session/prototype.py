"""
POC 1 — Lock the current user session.

Attempts multiple lock strategies observed in the wild for post-Big Sur macOS.
"""

from __future__ import annotations

import argparse

from agent.poc.poc_utils import CommandProbe, parse_dry_run_flag, require_confirmation, run_probe

APPROACH = "approach_01_lock_session"

PROBES = [
    CommandProbe(
        name="cgsession_suspend",
        command=[
            "/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession",
            "-suspend",
        ],
        description="Legacy Apple lock (often missing on Big Sur+ / Apple Silicon)",
    ),
    CommandProbe(
        name="osascript_lock_shortcut",
        command=[
            "osascript",
            "-e",
            'tell application "System Events" to key code 12 using {control down, command down}',
        ],
        description="Simulate Control+Command+Q lock shortcut",
    ),
    CommandProbe(
        name="pmset_displaysleepnow",
        command=["pmset", "displaysleepnow"],
        description="Sleep display; lock only if 'require password immediately' is set",
    ),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="POC: lock current macOS session")
    parser.add_argument("--dry-run", "-n", action="store_true", help="Print commands only")
    args = parser.parse_args(argv)
    dry_run = args.dry_run or parse_dry_run_flag(argv or [])

    print("=" * 60)
    print("POC 1 — Lock current user session")
    print("=" * 60)

    require_confirmation(not dry_run, APPROACH)

    for probe in PROBES:
        run_probe(probe, dry_run=dry_run)

    print("\nSee README.md for support matrix, permissions, and recommendation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
