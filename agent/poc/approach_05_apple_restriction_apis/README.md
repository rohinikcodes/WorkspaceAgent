# Approach 5 — Apple Restriction APIs (Family Controls)

## Implementation

Apple's **supported** path for preventing further use until approval.

### Frameworks

| Framework | Role |
|-----------|------|
| **FamilyControls** | Authorization via Family Sharing; opaque app/category tokens |
| **ManagedSettings** | Apply shields, block categories, restrict web |
| **DeviceActivity** | Schedules + headless extension monitoring |

`prototype.py` prints entitlement checklist and Swift reference — **cannot execute from Python**.

### Architecture for WorkspaceAgent integration (future)

```text
Python Agent (WorkspaceAgent)
    │ IPC (XPC / UNIX socket / DistributedNotification)
    ▼
FamilyControlsHelper.app (Swift, notarized)
    │ approve()  → clear ManagedSettingsStore shields
    │ block()    → store.shield.applicationCategories = .all()
    ▼
macOS Screen Time enforcement (kernel-supported)
```

## macOS version support

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| FamilyControls (Mac) | 12.0 Monterey | 13+ |
| ManagedSettings shields | 12.0+ | 14+ |
| DeviceActivity extensions | 12.0+ | 14+ |

## Required permissions

1. **Apple Developer entitlement approval** — `com.apple.developer.family-controls` (distribution)
2. **Family Sharing guardian authorization** at runtime
3. **MDM optional** — for institutional deployments
4. Separate bundle IDs for: main helper, Device Activity Monitor, Shield Configuration extensions

Development entitlement allows local testing; **TestFlight/App Store blocked** until distribution approval.

## Limitations

- **Apple review gate** — weeks/months; may be denied without clear parental-control narrative
- **Cannot be implemented in Python agent alone** — requires Swift helper + extensions
- **Shield vs block semantics** — shield overlays app; true hide requires correct ManagedSettings keys
- **Guardian device required** for initial FamilyControls authorization
- **Kids 13+ / Apple ID** edge cases per region
- **Not instant** — IPC + extension latency vs raw lock command

## Recovery steps

1. **Approve:** `ManagedSettingsStore.clearAllSettings()` in helper
2. **Emergency:** guardian disables restrictions in System Settings → Screen Time
3. **Bricked shields:** reboot; if persists, delete helper profile / reinstall
4. **Entitlement issues:** verify each extension bundle ID in Apple Developer portal

## Recommendation

**Strongest long-term production approach for Kids account governance.**

| Criteria | Rating |
|----------|--------|
| Apple-supported | **Yes** |
| Bypass resistance | **High** (relative to scripts) |
| Time to production | **Long** — entitlement + Swift helper |
| WorkspaceAgent fit | **Target architecture** for `MacOSAdapter` real implementation |
| Pairing with Approach 1 | Use **lock screen as immediate deny** while shields activate via IPC |

### Production roadmap

1. **Now (POC validated):** Simulated adapter + session lock fallback (Approach 1/3)
2. **Next:** Build notarized Swift `FamilyControlsHelper` with XPC
3. **Submit:** Family Controls distribution entitlement request
4. **Ship:** `MacOSAdapter.lock()` → XPC shield all; `unlock()` → clear store

**This is the safest durable approach** once Apple approves the entitlement.
