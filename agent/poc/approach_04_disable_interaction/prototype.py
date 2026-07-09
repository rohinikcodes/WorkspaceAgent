"""
POC 4 — Disable interaction using macOS APIs.

Explores non-Apple-entitlement interaction blocking (overlay / shield simulation).
Does NOT install a real overlay in this POC — documents and probes prerequisites.
"""

from __future__ import annotations

import argparse

from agent.poc.poc_utils import CommandProbe, parse_dry_run_flag, require_confirmation, run_probe

APPROACH = "approach_04_disable_interaction"

PROBES = [
    CommandProbe(
        name="check_accessibility_trust",
        command=["osascript", "-e", 'tell application "System Events" to get UI elements enabled'],
        description="Probe whether System Events automation is permitted",
    ),
    CommandProbe(
        name="screensaver_engine",
        command=[
            "/System/Library/CoreServices/ScreenSaverEngine.app/Contents/MacOS/ScreenSaverEngine",
        ],
        description="Launch screen saver (may block interaction if configured)",
    ),
    CommandProbe(
        name="pmset_assertions",
        command=["pmset", "-g", "assertions"],
        description="Inspect power assertions (context for sleep/idle enforcement)",
    ),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="POC: disable interaction")
    parser.add_argument("--dry-run", "-n", action="store_true")
    args = parser.parse_args(argv)
    dry_run = args.dry_run or parse_dry_run_flag(argv or [])

    print("=" * 60)
    print("POC 4 — Disable interaction (overlay / shield simulation)")
    print("=" * 60)
    print(
        "\nNote: Production overlay would require a signed helper app using\n"
        "NSWindow at CGShieldingWindowLevel or SwiftUI full-screen shield.\n"
        "This POC only probes supporting signals.\n"
    )

    require_confirmation(not dry_run, APPROACH)

    for probe in PROBES:
        run_probe(probe, dry_run=dry_run)

    print("\nSee README.md for architecture notes and recommendation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
