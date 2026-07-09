"""
POC 2 — Fullscreen shield requirement checklist.

Prints evaluation results against each requirement. No GUI is created.
"""

from __future__ import annotations

REQUIREMENTS = [
    {
        "id": "auto_launch",
        "requirement": "Launches automatically",
        "verdict": "PASS (with LaunchAgent/SMAppService)",
        "notes": "Use KeepAlive + WaitForGUI; Kids user can remove ~/LaunchAgents unless restricted",
    },
    {
        "id": "above_apps",
        "requirement": "Always above all applications",
        "verdict": "PARTIAL",
        "notes": "CGShieldingWindowLevel + fullScreenAuxiliary; not above system UI",
    },
    {
        "id": "spaces",
        "requirement": "Survives Spaces switching",
        "verdict": "PASS (with flags)",
        "notes": "canJoinAllSpaces + fullScreenAuxiliary + LSUIElement agent",
    },
    {
        "id": "mission_control",
        "requirement": "Survives Mission Control",
        "verdict": "FAIL",
        "notes": "No public API; shield hidden during Mission Control",
    },
    {
        "id": "standard_user_close",
        "requirement": "Cannot be closed by standard user",
        "verdict": "FAIL",
        "notes": "Force Quit, killall, reboot, LaunchAgent edit always possible",
    },
    {
        "id": "approve_dismiss",
        "requirement": "Disappears only after APPROVE",
        "verdict": "PASS (by design)",
        "notes": "IPC hideShield() on ACCESS_APPROVED; helper must stay running",
    },
]

TECH_EVALUATION = [
    ("NSWindow", "Usable; NSPanel preferred for non-activating overlay"),
    ("Window Levels", "CGShieldingWindowLevel primary; +1 undocumented"),
    ("Accessibility", "Not required for shield display; does not prevent bypass"),
    ("LaunchAgent", "Required for auto-start; pair with KeepAlive"),
    ("SwiftUI", "UI only; bridge to AppKit for window control"),
    ("AppKit", "Recommended host for shield implementation"),
]


def main() -> int:
    print("=" * 70)
    print("POC 2 — Fullscreen Shield Window Checklist")
    print("=" * 70)

    print("\n--- Requirements ---\n")
    for item in REQUIREMENTS:
        print(f"[{item['verdict']}] {item['requirement']}")
        print(f"         {item['notes']}\n")

    print("--- Technology evaluation ---\n")
    for name, detail in TECH_EVALUATION:
        print(f"  {name:16} {detail}")

    print("\n--- Overall ---")
    print(
        "  Shield window is FEASIBLE as a managed overlay with documented gaps.\n"
        "  Not feasible as sole tamper-proof control for standard users.\n"
        "  See LIMITATIONS.md and REFERENCE_ShieldWindow.swift for details."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
