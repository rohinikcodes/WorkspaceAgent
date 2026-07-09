# Approach 1 — Lock Current User Session

## Implementation

`prototype.py` probes three lock techniques in order:

1. **CGSession -suspend** — historical `Menu Extras/User.menu/.../CGSession`
2. **osascript key code 12** — synthetic **⌃⌘Q** lock shortcut via System Events
3. **pmset displaysleepnow** — display sleep (lock depends on system setting)

```bash
python3 -m agent.poc.approach_01_lock_session.prototype --dry-run
python3 -m agent.poc.approach_01_lock_session.prototype
```

## macOS version support

| Technique | 10.15 Catalina | 11 Big Sur | 12–14 Ventura/Sonoma | 15 Sequoia | Apple Silicon |
|-----------|----------------|------------|----------------------|------------|---------------|
| CGSession -suspend | Often present | **Often removed** | Unreliable | Unreliable | Unreliable |
| osascript ⌃⌘Q | Yes | Yes | Yes | Yes | Yes (with permissions) |
| pmset displaysleepnow | Yes | Yes | Yes | Yes | Yes |

## Required permissions

| Technique | Permission |
|-----------|------------|
| CGSession | None when binary exists |
| osascript / System Events | **Privacy → Automation** (caller → System Events) and often **Accessibility** for the parent process |
| pmset displaysleepnow | None; effectiveness depends on **Lock Screen → Require password** setting |

Agent running headless/background must be granted Automation to Terminal/Python/Electron host.

## Limitations

- **Not authoritative** — user can unlock with account password immediately; session stays active underneath
- **CGSession path removed** on modern installs — cannot rely on it alone
- **Shortcut simulation fails** if user remapped lock shortcut or disabled it
- **Display sleep** is not a true lock unless password-on-wake is configured
- **Kids account** can still switch users if Fast User Switching enabled and agent lacks admin controls
- Does **not** stop background processes or network activity

## Recovery steps

1. Enter Kids account password at lock screen to resume
2. If display slept only: wake display, authenticate
3. If Automation blocked: System Settings → Privacy & Security → Automation → enable for agent host
4. If agent loop re-locks: call `AccessStateManager.approve()` in production stack (future) or stop agent process from admin session

## Recommendation

**Viable as a soft enforcement layer, not as sole production control.**

| Criteria | Rating |
|----------|--------|
| Speed | Fast |
| Safety (data loss) | High — no app termination |
| Reliability across macOS versions | **Medium** — multi-fallback required |
| Bypass resistance | **Low** — password unlock restores access |
| Fit for WorkspaceAgent MVP | **Good interim** until Apple entitlement path is approved |

**Production guidance:** Use lock as the **default deny action** paired with state manager, but plan migration to Approach 5 for durable restrictions. Prefer **osascript key code 12** with verified Automation grants; keep **pmset displaysleepnow** as secondary fallback only when lock-screen policy is centrally configured.
