# Approach 4 — Disable Interaction (Overlay / Accessibility)

## Implementation

This POC documents interaction blocking **without** Apple's Family Controls entitlement.

### Prototype probes

1. **System Events accessibility** — can automation see/control UI?
2. **ScreenSaverEngine** — legacy full-screen saver as crude blocker
3. **pmset assertions** — context for idle enforcement

### Documented (not coded) production overlay pattern

```text
Signed helper.app (Swift/AppKit)
  → NSWindow.level = .screenSaver + 1  (CGShieldingWindowLevel)
  → ignoresMouseEvents = false
  → collectionBehavior = [.fullScreenAuxiliary, .canJoinAllSpaces]
  → Python agent IPC: show_shield() / hide_shield()
```

```bash
python3 -m agent.poc.approach_04_disable_interaction.prototype --dry-run
```

## macOS version support

| Technique | 10.15–15 | Apple Silicon | Notes |
|-----------|----------|---------------|-------|
| Custom shield window | Yes | Yes | Requires separate GUI binary |
| ScreenSaverEngine | Yes | Yes | Easily dismissed with keypress |
| AX API event tap | Partial | Partial | SIP + TCC restricted |

## Required permissions

| Component | Permission |
|-----------|------------|
| Overlay helper | **Screen Recording** or **Accessibility** (depends on technique) |
| System Events automation | Automation + often Accessibility |
| Distribution | **Notarized** helper app for managed deployment |

## Limitations

- **Custom overlay bypass** — Force Quit, reboot, another admin user
- **Not a supported Apple parental API** — may break on OS updates
- **Python agent cannot reliably host shield** — needs GUI process
- **Screen saver** is trivially dismissed
- **No MDM guarantee** without Device Management profile
- **Accessibility grants are broad** — security review concern for Kids device

## Recovery steps

1. Approve via WorkspaceAgent → hide shield helper
2. If overlay stuck: admin kills helper process `pkill -f ShieldHelper`
3. Revoke Accessibility if over-privileged after test
4. Safe mode boot if window server wedged (rare)

## Recommendation

**Use only as a supplemental UX layer, not authoritative enforcement.**

| Criteria | Rating |
|----------|--------|
| User experience | Can show custom "ask parent" message |
| Security | **Weak** — bypassable |
| Engineering cost | High — separate signed GUI helper |
| App Store / notarization | Standard notarization, no special entitlement |

**Production guidance:** If custom messaging is required before Apple approves Family Controls, build a **minimal notarized shield helper** triggered by `MacOSAdapter`. Do **not** rely on Python-only AX scripting for enforcement.
