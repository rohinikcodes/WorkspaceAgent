# Approach 2 — Log Out Current User

## Implementation

`prototype.py` probes logout mechanisms:

1. **osascript log out** — standard logout with delay
2. **osascript log out with options** — shorter timeout, non-cancellable
3. **launchctl bootout gui/$UID** — immediate GUI session teardown
4. **launchctl reboot logout** — fast logout, skips save dialogs

```bash
python3 -m agent.poc.approach_02_logout_user.prototype --dry-run
```

## macOS version support

| Technique | 10.15 | 11+ | 12–15 | Notes |
|-----------|-------|-----|-------|-------|
| osascript log out | Yes | Yes | Yes | 2-minute default delay |
| launchctl bootout gui/UID | 10.11+ | Yes | Yes | Preferred admin CLI path |
| launchctl reboot logout | Yes | Yes | Yes | Must run as target user |

## Required permissions

| Technique | Permission |
|-----------|------------|
| osascript log out | Automation → System Events |
| launchctl bootout | Typically **same user** without sudo; cross-user needs **admin/root** |
| Agent on Kids account | Can self-logout; cannot logout other users without elevated helper |

## Limitations

- **Data loss risk** on fast paths (`bootout`, `reboot logout`) — unsaved work discarded
- **Graceful logout can be blocked** — apps show modal "don't quit" dialogs
- **Kids can log back in** immediately unless paired with parental controls
- **Disruptive UX** — full session loss, not a pause
- **Agent must restart** at login unless installed as LaunchDaemon in admin context
- **Not reversible remotely** without separate approve flow + user cooperation

## Recovery steps

1. Log back into Kids account at login window
2. If logout hung: admin session → `sudo launchctl bootout gui/$(id -u kidsuser)`
3. Restore unsaved documents from app auto-save / Versions if available
4. Re-launch WorkspaceAgent via LaunchAgent after login

## Recommendation

**Not recommended as primary deny action for WorkspaceAgent.**

| Criteria | Rating |
|----------|--------|
| Effectiveness | High — fully ends session |
| Safety | **Low–Medium** — data loss, disruptive |
| Reliability | Medium — graceful path blockable |
| Operational complexity | High — agent lifecycle across logout |
| Parent UX | Poor for short "deny" periods |

**Production guidance:** Reserve logout for **severe policy violations** or end-of-session, not routine deny/approve toggling. If used, prefer **`launchctl bootout gui/$UID`** with documented data-loss warning, not osascript delay.
