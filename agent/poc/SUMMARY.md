# POC 1 — Cross-Approach Summary & Production Recommendation

## Evaluation matrix

| Approach | Stops use immediately | Data safe | Reliable modern macOS | Bypass resistance | Agent-only (Python) | Apple-supported |
|----------|----------------------|-----------|----------------------|-------------------|---------------------|-----------------|
| 1. Lock session | Yes (UI) | Yes | Medium | Low | Partial | Informal |
| 2. Logout user | Yes | **Risk** | Medium | Low (re-login) | Partial | Informal |
| 3. Login window | Yes (UI) | Yes | Medium | Low–Medium | Partial | Informal |
| 4. Disable interaction | Yes (UI) | Yes | Low–Medium | **Low** | **No** (needs helper) | No |
| 5. Apple restrictions | Yes (apps) | Yes | **High** | **High** | **No** (needs Swift) | **Yes** |

## Safest production strategy (recommended)

### Phase A — Immediate (no entitlement)

Use **Approach 3 (lock → loginwindow)** as the real `MacOSAdapter.lock()` implementation:

1. Primary: `osascript` **key code 12** (⌃⌘Q)
2. Fallback: `pmset displaysleepnow` only when MDM enforces password-on-wake
3. Do **not** rely on CGSession path

Use **Approach 1** semantics for `unlock()`:

- Unlock = user/guardian authenticates at lock screen (no OS command required)
- Agent `approve()` only updates `AccessStateManager`; optional helper dismisses custom shield later

### Phase B — Durable (entitlement path)

Implement **Approach 5** as Swift `FamilyControlsHelper`:

- `block()` → `ManagedSettingsStore` shields all categories
- `approve()` → `clearAllSettings()`
- DeviceActivity extension keeps rules alive when Python agent idle

### Explicitly avoid as default

| Approach | Why |
|----------|-----|
| **Logout (2)** | Data loss, agent restart, poor deny/approve UX |
| **Overlay only (4)** | Bypassable, high build cost, weak alone |

## Test plan on physical Mac

1. Create **Kids** test user (non-production)
2. Run each `prototype.py --dry-run`, then live one at a time
3. Record per macOS version: success, permission prompt, recovery time
4. Document Fast User Switching state
5. File Apple entitlement request in parallel if Phase B approved

## Decision

**Short term:** Lock screen (Approaches 1 + 3 combined fallback chain) via `MacOSAdapter` when moving past simulation.

**Long term:** Family Controls helper (Approach 5) as the authoritative enforcement layer, with lock screen as emergency instant deny.

This minimizes data loss, avoids logout churn, and aligns with Apple's supported parental-control APIs.
