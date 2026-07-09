/**
 * REFERENCE ONLY — not compiled by WorkspaceAgent Python project.
 * AppKit shield panel prototype for POC 2 evaluation.
 *
 * Build in Xcode as macOS App (Swift 5.9+, deployment target 12.0+).
 * Set LSUIElement = YES in Info.plist.
 */

import AppKit

final class ShieldPanelController: NSObject {
    private var panels: [NSPanel] = []
    private let shieldColor = NSColor(calibratedWhite: 0.05, alpha: 0.92)

    func showShield() {
        NSApp.setActivationPolicy(.accessory)
        hideShield()

        for screen in NSScreen.screens {
            let panel = buildPanel(for: screen)
            panels.append(panel)
            panel.orderFrontRegardless()
        }
    }

    func hideShield() {
        for panel in panels {
            panel.orderOut(nil)
            panel.close()
        }
        panels.removeAll()
    }

    private func buildPanel(for screen: NSScreen) -> NSPanel {
        let frame = screen.frame

        let panel = NSPanel(
            contentRect: frame,
            styleMask: [.borderless, .nonactivatingPanel],
            backing: .buffered,
            defer: false,
            screen: screen
        )

        // --- Window level ---
        // CGShieldingWindowLevel: above normal apps & most fullscreen spaces
        // Test CGShieldingWindowLevel()+1 per target macOS if gaps appear
        panel.level = NSWindow.Level(rawValue: Int(CGShieldingWindowLevel()))

        // --- Spaces / fullscreen ---
        panel.collectionBehavior = [
            .canJoinAllSpaces,
            .fullScreenAuxiliary,
            .stationary,
            .ignoresCycle,
        ]

        panel.isOpaque = false
        panel.backgroundColor = shieldColor
        panel.hasShadow = false
        panel.hidesOnDeactivate = false
        panel.ignoresMouseEvents = false  // block clicks
        panel.isFloatingPanel = true
        panel.becomesKeyOnlyIfNeeded = true

        // Optional: reduce legacy capture visibility (not a security boundary)
        panel.sharingType = .readOnly

        let label = NSTextField(labelWithString: "Access blocked — waiting for approval")
        label.textColor = .white
        label.font = .systemFont(ofSize: 28, weight: .semibold)
        label.alignment = .center
        label.frame = NSRect(x: 0, y: frame.height / 2 - 20, width: frame.width, height: 40)
        label.autoresizingMask = [.width, .minYMargin, .maxYMargin]

        let content = NSView(frame: NSRect(origin: .zero, size: frame.size))
        content.addSubview(label)
        panel.contentView = content

        return panel
    }
}

// MARK: - IPC stub (WorkspaceAgent APPROVE)

enum ShieldCommand: String {
    case show
    case hide
}

final class ShieldIPCServer {
    private let controller = ShieldPanelController()

    func handle(command: ShieldCommand) {
        switch command {
        case .show:
            controller.showShield()
        case .hide:
            controller.hideShield()
        }
    }
}

// Production: listen on Unix socket e.g. /tmp/workspaceagent-shield.sock
// Python AccessController → MacOSAdapter.lock() sends "show"
// AccessStateManager.approve() → MacOSAdapter.unlock() sends "hide"
