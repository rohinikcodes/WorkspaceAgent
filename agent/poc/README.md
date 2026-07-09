# Proof of Concept 1 — Kids Account Access Control

Research prototypes to determine the safest production approach for immediately
stopping or allowing usage of a managed **Kids** macOS account.

## Scope

- **Isolated experiments only** — not wired into production architecture
- **No changes** to dispatcher, controller, collectors, or storage
- Run each prototype **on a test Mac** with a dedicated Kids test user

## Approaches

| # | Folder | Technique |
|---|--------|-----------|
| 1 | `approach_01_lock_session/` | Lock current GUI session |
| 2 | `approach_02_logout_user/` | Log out current user |
| 3 | `approach_03_login_window/` | Return to login window (session suspend) |
| 4 | `approach_04_disable_interaction/` | Block interaction via overlay / accessibility |
| 5 | `approach_05_apple_restriction_apis/` | Family Controls / ManagedSettings |

## How to run

```bash
cd agent/poc
python3 -m approach_01_lock_session.prototype --dry-run   # safe everywhere
python3 -m approach_01_lock_session.prototype             # macOS test machine only
```

Always start with `--dry-run`. Use a non-production Kids test account.

## Executive summary

See [SUMMARY.md](SUMMARY.md) for cross-approach comparison and production recommendation.

## POC 2 — Fullscreen shield window

See [poc2_fullscreen_shield/README.md](poc2_fullscreen_shield/README.md) for shield overlay feasibility (NSWindow levels, Mission Control gaps, LaunchAgent, bypass catalog).
