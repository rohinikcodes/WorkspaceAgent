# Approach 3 — Switch Back to Login Window

## Implementation

Goal: show **loginwindow** authentication without tearing down the full user session.

`prototype.py` tests:

1. **CGSession -suspend** — traditional session suspend
2. **Lock shortcut (⌃⌘Q)** — modern equivalent on many systems
3. **Fast User Switching probe** — reads `MultipleSessionEnabled` to assess bypass risk

## macOS version support

| Technique | 10.15 | 11 Big Sur+ | 12–15 | Apple Silicon |
|-----------|-------|-------------|-------|---------------|
| CGSession -suspend | Sometimes | Rare | Rare | Rare |
| Lock → loginwindow | Yes | Yes | Yes | Yes |
| True session detach | N/A without CGSession | **Degraded** | **Degraded** | **Degraded** |

On modern macOS, **lock screen ≈ login window auth** but user session processes often remain running in background.

## Required permissions

Same as Approach 1 for lock-based paths. Reading defaults requires no special permission.

## Limitations

- **Semantically different from true logout** — apps may continue running behind lock
- **CGSession removal** breaks historical "suspend" semantics
- **Fast User Switching** allows switching to another account without unlocking Kids
- **Screen sharing / SSH** sessions may remain active
- Unlock with Kids password restores prior desktop state instantly

## Recovery steps

1. Authenticate as Kids user — returns to prior session
2. Admin can disable Fast User Switching: System Settings → Users & Groups
3. If stuck at loginwindow: hard reboot as last resort
4. Verify no orphaned full-screen apps after unlock

## Recommendation

**Best balance for short deny periods if lock reliability is validated on target hardware.**

| Criteria | Rating |
|----------|--------|
| vs full logout | Safer, faster resume |
| vs true suspend | **Weaker** on modern macOS |
| Bypass resistance | Low–Medium |
| WorkspaceAgent fit | **Preferred soft deny** over logout |

**Production guidance:** Treat "login window" as **lock screen enforcement** in practice. Disable Fast User Switching on managed Kids Macs. Pair with Approach 5 for app-level shields.
