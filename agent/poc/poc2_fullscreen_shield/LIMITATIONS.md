# POC 2 — Fullscreen Shield Limitations

Exhaustive limitation catalog for WorkspaceAgent shield window research.

---

## 1. NSWindow / NSPanel limitations

| Limitation | Severity | Detail |
|------------|----------|--------|
| Not above Mission Control | **High** | System UI takes precedence during Mission Control / App Exposé |
| Fullscreen Space gaps | **Medium** | Without `.fullScreenAuxiliary` + agent policy, overlay stays on desktop Space |
| `CGShieldingWindowLevel + 1` undocumented | **Medium** | May break on OS updates; GPU/fullscreen OpenGL conflicts reported |
| Multi-monitor drift | **Medium** | Display layout changes require panel rebuild |
| Stage Manager | **Medium** | Window grouping may affect visibility (test Sequoia+) |
| Menu bar / notch overlap | **Low** | Shield should cover full `NSScreen.frame` including menu bar area |
| `makeKeyAndOrderFront` side effects | **Low** | May reset `sharingType`; prefer `orderFrontRegardless()` |
| Modal system alerts | **Medium** | Apple system dialogs (updates, permissions) may appear above shield |
| Screen saver / lock screen | **High** | Lock screen is separate from shield; lock (POC 1) complements overlay |

---

## 2. Window level limitations

| Level strategy | Survives app fullscreen | Survives Mission Control | Apple-supported |
|----------------|-------------------------|--------------------------|-----------------|
| `floating` | No | No | Yes |
| `statusBar` | No | No | Yes |
| `mainMenu` | No | No | Yes |
| `CGShieldingWindowLevel` | **Often** | **No** | Informal |
| `CGShieldingWindowLevel + 1` | **Often** | **No** | **No** |
| `screenSaverWindowLevel` | Varies | **No** | Informal |
| `assistiveTechHighWindow` | Often | **No** | Informal |

**Mouse cursor:** No public API draws above the hardware cursor (documented limitation).

---

## 3. Accessibility limitations

| Claim | Reality |
|-------|---------|
| AX required for shield | **False** for display-only panel |
| AX blocks all keyboard input | **False** — system shortcuts (⌥⌘⎋, ⌃⌘Q, ⌘Tab) not fully interceptable |
| Input Monitoring blocks keys | Partial; requires separate TCC permission; still not complete |
| AX improves "unclosable" | **False** — does not prevent Force Quit |

**Risk:** Requesting Accessibility for unrelated features increases attack surface and parental trust burden.

---

## 4. LaunchAgent limitations

| Limitation | Detail |
|------------|--------|
| User-writable plists | Standard user can delete `~/Library/LaunchAgents/*.plist` unless restricted |
| `KeepAlive` restart loop | User can `launchctl bootout` if permitted |
| WindowServer race | UI may fail if launched before GUI ready — need `WaitForGUI()` |
| No pre-login shield (default) | `LoginWindow` session requires `canBecomeVisibleWithoutLogin` — rarely supported now |
| Login Items disable | User with permission can disable SMAppService login item |
| Sleep/wake | Panel may need re-show on `NSWorkspace.screensDidWakeNotification` |
| Crash loop | `KeepAlive` can spin if shield crashes on launch — add throttle |

---

## 5. SwiftUI limitations

| Limitation | Detail |
|------------|--------|
| Window level control | Requires `NSWindow` bridge via `NSViewRepresentable` / `NSHostingController` |
| Per-screen panels | Easier in pure AppKit |
| `WindowGroup` scene | Not suitable for always-on-top shield |
| Lifecycle | SwiftUI app may activate Dock icon unless `LSUIElement` set |

**Recommendation:** SwiftUI for message UI inside panel; AppKit for panel lifecycle.

---

## 6. AppKit advantages & gaps

**Advantages:**
- `NSPanel` non-activating overlay pattern is proven (menu bar apps, Alfred-style)
- Fine-grained `collectionBehavior`
- `orderFrontRegardless()` without stealing focus

**Gaps:**
- Cannot prevent admin intervention
- Cannot block hardware power button
- Cannot prevent Recovery Mode

---

## 7. "Standard user cannot close" — reality check

| Control | Achievable? |
|---------|-------------|
| Hide close button (borderless) | Yes |
| Prevent Dock quit icon | Yes (`LSUIElement`) |
| Prevent Force Quit | **No** |
| Prevent `kill` from Terminal | Only if Terminal absent |
| Prevent LaunchAgent removal | Only with MDM / parental folder ACL |
| Prevent reboot | **No** |
| Prevent seeing other windows in Mission Control | **No** |

**Practical standard:** Shield is **nuisance-resistant**, not **tamper-proof**.

---

## 8. APPROVE-only dismissal

| Requirement | Implementation |
|-------------|----------------|
| Shield ignores user click | `ignoresMouseEvents = false` but no close button; no ESC handler |
| Only APPROVE hides | IPC `hide` command from Python on `ACCESS_APPROVED` |
| Re-show on BLOCK | IPC `show` on `ACCESS_BLOCKED` |
| Agent offline | Shield should remain until approve OR watchdog policy (out of scope) |

**Failure mode:** If Python agent dies but shield stays, guardian needs admin kill of helper — document recovery.

---

## 9. macOS version matrix (test before production)

| Version | Shield over fullscreen | Mission Control | Family Controls pairing |
|---------|------------------------|-----------------|-------------------------|
| 12 Monterey | Test required | Hidden | Available |
| 13 Ventura | Test required | Hidden | Available |
| 14 Sonoma | Test required | Hidden | Available |
| 15 Sequoia | Test required | Hidden | Available |

Apple Silicon and Intel may differ in fullscreen Space behavior.

---

## 10. Recovery steps (guardian)

1. `AccessStateManager.approve()` → IPC hide shield
2. If stuck: `pkill WorkspaceAgentShield` from admin account
3. `launchctl bootout gui/$UID/com.workspaceagent.shield`
4. Remove plist if corrupted
5. Safe Mode uninstall helper
6. Last resort: reboot

---

## 11. Final recommendation

| Goal | Recommendation |
|------|----------------|
| Immediate deny UX | **Build AppKit `NSPanel` shield** per `REFERENCE_ShieldWindow.swift` |
| Auto-launch | **SMAppService** (13+) with LaunchAgent fallback + `KeepAlive` |
| Spaces | `.canJoinAllSpaces` + `.fullScreenAuxiliary` |
| Mission Control | **Accept gap**; document as known limitation |
| Standard user tamper | Combine shield + **no admin** + **no Terminal** + **MDM** |
| Durable enforcement | **Family Controls** under shield (POC 1 Approach 5) |
| APPROVE dismissal | **Unix socket IPC** from Python agent to Swift helper |

**Do not rely on shield alone** for Kids account security. Use it as the visual/interaction layer in a layered model.
