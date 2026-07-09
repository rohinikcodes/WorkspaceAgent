# POC 2 — Fullscreen Shield Window Feasibility

**Question:** Can a macOS application create a fullscreen shield window that:

| Requirement | Short answer |
|-------------|--------------|
| Launches automatically | **Yes** (LaunchAgent / SMAppService) |
| Always above all applications | **Mostly** (not 100%) |
| Survives Spaces switching | **Yes** (with correct `collectionBehavior`) |
| Survives Mission Control | **No** (system UI wins) |
| Cannot be closed by standard user | **No** (bypass always exists) |
| Disappears only after WorkspaceAgent APPROVE | **Yes** (if helper stays running and IPC works) |

**Verdict:** A shield window is a **strong UX deterrent** for a standard Kids account, but **not a security boundary**. Pair with Family Controls (POC 1 / Approach 5) for durable enforcement.

---

## Files in this POC

| File | Purpose |
|------|---------|
| [README.md](README.md) | This document |
| [REFERENCE_ShieldWindow.swift](REFERENCE_ShieldWindow.swift) | AppKit reference implementation (not production) |
| [checklist.py](checklist.py) | Requirement checklist runner |
| [LIMITATIONS.md](LIMITATIONS.md) | Exhaustive limitation catalog |

---

## Technology evaluation

### NSWindow vs NSPanel vs SwiftUI

| Technology | Suitability | Notes |
|------------|-------------|-------|
| **AppKit `NSPanel`** | **Recommended** | Non-activating panel, overlay patterns (Alfred, menu bar tools) |
| **AppKit `NSWindow`** | Good | Works; panel is better for click-blocking overlay |
| **SwiftUI** | Partial | Use `NSHostingView` + AppKit bridge for level/behavior control |
| **Pure Python** | **No** | Cannot host `NSWindow`; needs signed helper binary |

SwiftUI alone cannot set `CGShieldingWindowLevel`, `collectionBehavior`, or `sharingType` without an AppKit bridge.

### Window levels (Z-order)

macOS composes windows in layers. Relevant constants (approximate):

| Level | Constant | Typical use | Above fullscreen apps? |
|-------|----------|-------------|------------------------|
| 0 | `normal` | Standard windows | No |
| 3 | `floating` | Palettes | No |
| 25 | `statusBar` | Status items | Rarely |
| 24 | `mainMenu` | Menu bar | No |
| ~200 | `modalPanel` | Sheets | No |
| Shield | `CGShieldingWindowLevel()` | Fullscreen app shield | **Target layer** |
| Shield+1 | `CGShieldingWindowLevel() + 1` | Over fullscreen | **Works often; Apple discourages** |
| 1000 | `screenSaverWindowLevel` | Screen saver | High |
| High | `assistiveTechHighWindow` | AX overlays | Very high Z-index |

**Recommended starting configuration:**

```swift
panel.level = NSWindow.Level(rawValue: Int(CGShieldingWindowLevel()))
panel.collectionBehavior = [
    .canJoinAllSpaces,
    .fullScreenAuxiliary,
    .stationary,
    .ignoresCycle,
]
panel.hidesOnDeactivate = false
```

Some developers use `CGShieldingWindowLevel() + 1` to sit above native fullscreen spaces. Apple does not document this as supported; test per macOS major version.

### Spaces & fullscreen survival

Required flags:

```swift
.canJoinAllSpaces        // visible on every Space
.fullScreenAuxiliary     // allowed in other apps' fullscreen Spaces
.stationary              // resist Exposé repositioning
.ignoresCycle             // excluded from Cmd+` cycle
```

Also set:

```swift
NSApp.setActivationPolicy(.accessory)  // LSUIElement agent
panel.isFloatingPanel = true
panel.becomesKeyOnlyIfNeeded = true
```

**Known gap:** When user swipes to another app's **native fullscreen Space**, overlay may disappear unless `fullScreenAuxiliary` + agent policy are correct. Behavior differs across Monterey / Ventura / Sonoma / Sequoia.

### Mission Control

**Cannot reliably survive Mission Control.**

- At Mission Control activation, WindowServer prioritizes system transition UI
- Windows at `CGShieldingWindowLevel` are **hidden or deprioritized** during Exposé/Mission Control
- No public API places a window above Mission Control thumbnails and desktop picker
- **Workaround hacks** (re-show on `NSWorkspace.activeSpaceDidChangeNotification`) are fragile

**Implication:** Child may see other Spaces/apps momentarily in Mission Control before shield restores.

### Accessibility (AX)

| Use case | Accessibility required? |
|----------|-------------------------|
| Display shield panel only | **No** |
| Block keyboard shortcuts globally | **Partial** — cannot intercept all system keys without Input Monitoring |
| Detect running apps | **Yes** (Automation / AX) |
| Click-through overlay | `ignoresMouseEvents = true` — no AX |
| Prevent Force Quit UI | **No** — not possible for standard apps |

Granting **Accessibility** to a parental agent is a broad trust decision. Prefer **not** requiring AX for the shield itself.

### LaunchAgent (auto-launch)

**Post-login auto-start (Kids user):**

```xml
<!-- ~/Library/LaunchAgents/com.workspaceagent.shield.plist -->
<key>Label</key><string>com.workspaceagent.shield</string>
<key>ProgramArguments</key>
<array>
  <string>/Applications/WorkspaceAgentShield.app/Contents/MacOS/WorkspaceAgentShield</string>
</array>
<key>RunAtLoad</key><true/>
<key>KeepAlive</key><true/>
<key>LimitLoadToSessionType</key><string>Aqua</string>
<key>ProcessType</key><string>Interactive</string>
```

| Mechanism | Auto-launch | Survives kill | Notes |
|-----------|-------------|---------------|-------|
| `LaunchAgent` + `KeepAlive` | Yes | **Restarts** | Kids user can edit `~/Library/LaunchAgents` unless restricted |
| `SMAppService` (macOS 13+) | Yes | User can disable in Login Items | Preferred modern API |
| `LaunchDaemon` | No GUI | N/A | Cannot draw windows |

**Race condition:** Wait for `WindowServer` before creating panel (see POC 1 LaunchAgent notes).

### WorkspaceAgent APPROVE integration

```text
Python WorkspaceAgent                    Swift ShieldHelper.app
        │                                          │
        │  block() / ACCESS_BLOCKED                │
        ├──────── UNIX socket / XPC ──────────────►│ showShield()
        │                                          │
        │  approve() / ACCESS_APPROVED             │
        ├──────── UNIX socket / XPC ──────────────►│ hideShield()
```

Shield must **not** self-dismiss on click. Only IPC `hideShield()` after `AccessStateManager.approve()`.

---

## Standard-user bypass catalog

A **standard (non-admin) Kids user** can potentially:

| Bypass | Difficulty | Mitigation |
|--------|------------|------------|
| **Force Quit** (⌥⌘⎋) | Easy if app listed | LSUIElement hides from Dock; may still appear in Force Quit |
| **killall WorkspaceAgentShield** | Easy if Terminal allowed | Remove Terminal; MDM profile |
| **Log out / switch user** | Easy if enabled | Disable Fast User Switching; lock screen |
| **Reboot holding power** | Easy | Physical control; out of software scope |
| **Safe Mode** | Medium | Reduces agents; admin oversight |
| **Mission Control** glimpse | Easy | Cannot fully prevent |
| **Edit LaunchAgent plist** | Easy unless folder restricted | Parent admin + MDM |
| **Revoke Privacy permissions** | N/A for basic shield | — |
| **Second display** (unshielded) | Medium on multi-monitor | Shield **all** `NSScreen` frames |
| **Screen Time / parental** override | N/A | Guardian path is feature not bug |

**Conclusion:** "Cannot be closed by standard user" is **not achievable** with only an overlay app. It is **achievable enough** when combined with:

- No admin rights
- No Terminal
- MDM-managed LaunchAgent
- `KeepAlive` restart
- Family Controls shields underneath

---

## Multi-monitor requirement

Create one borderless panel per `NSScreen`, or a single window spanning unified desktop frame. Failure to cover secondary displays leaves a usable desktop.

---

## Recommended architecture

```text
WorkspaceAgentShield.app  (Swift, LSUIElement, notarized)
  ├── ShieldPanelController (AppKit)
  ├── LaunchAgent / SMAppService registration
  └── IPCServer (socket)

WorkspaceAgent (Python, existing)
  └── MacOSAdapter.lock()  → IPC showShield()
      MacOSAdapter.unlock() → IPC hideShield()  [after APPROVE]
```

**Phase 1:** AppKit shield + LaunchAgent + IPC (this POC)  
**Phase 2:** Add Family Controls `ManagedSettings` shields (POC 1 Approach 5)

---

## Run checklist

```bash
python3 -m agent.poc.poc2_fullscreen_shield.checklist
```

See [LIMITATIONS.md](LIMITATIONS.md) for the full matrix by macOS version.
