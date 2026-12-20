import AppKit

/// The media and brightness keys (volume, mute, brightness, play/pause, next, previous) while a mirror window has the
/// keyboard and the pointer is over the mirrored screen: they go to that device and leave this Mac alone (#53), as
/// every other key already does there. macOS hands these keys to no window (NX_SYSDEFINED events), so a tap takes
/// them, only while such a window is focused. Pointer elsewhere, or another window in front: this Mac's as usual.
@MainActor final class MirrorMediaKeys {
    static let shared = MirrorMediaKeys()

    private var tap: CFMachPort?
    private var source: CFRunLoopSource?
    private weak var view: MirrorScreenView?
    private var trustWatch: Timer?

    var active: Bool { tap != nil }

    /// `view`'s window just became key. Nothing happens when macOS won't allow a tap (Accessibility off).
    func start(for view: MirrorScreenView) {
        if active { stop() }
        let mask = CGEventMask(1) << 14 // NX_SYSDEFINED
        let callback: CGEventTapCallBack = { _, type, event, refcon in
            guard let refcon else { return Unmanaged.passUnretained(event) }
            let me = Unmanaged<MirrorMediaKeys>.fromOpaque(refcon).takeUnretainedValue()
            return MainActor.assumeIsolated { me.handle(type, event) }
        }
        guard let t = CGEvent.tapCreate(tap: .cgSessionEventTap, place: .headInsertEventTap, options: .defaultTap,
                                        eventsOfInterest: mask, callback: callback,
                                        userInfo: Unmanaged.passUnretained(self).toOpaque()) else { return }
        let s = CFMachPortCreateRunLoopSource(nil, t, 0)
        CFRunLoopAddSource(CFRunLoopGetMain(), s, .commonModes)
        CGEvent.tapEnable(tap: t, enable: true)
        tap = t
        source = s
        self.view = view
        // Accessibility can be turned off while the tap is in: take it away at once (#49).
        trustWatch = Timer.scheduledTimer(withTimeInterval: 0.5, repeats: true) { _ in
            MainActor.assumeIsolated { if !Controller.canStillTap() || !AXIsProcessTrusted() { MirrorMediaKeys.shared.stop() } }
        }
    }

    /// Stops when `view` (or nothing in particular) is the one it serves.
    func stop(for view: MirrorScreenView? = nil) {
        if let view, self.view !== view { return }
        trustWatch?.invalidate()
        trustWatch = nil
        if let t = tap { CGEvent.tapEnable(tap: t, enable: false); CFMachPortInvalidate(t) }
        if let s = source { CFRunLoopRemoveSource(CFRunLoopGetMain(), s, .commonModes) }
        tap = nil
        source = nil
        self.view = nil
    }

    private func handle(_ type: CGEventType, _ event: CGEvent) -> Unmanaged<CGEvent>? {
        if type == .tapDisabledByTimeout || type == .tapDisabledByUserInput {
            guard Controller.canStillTap(), AXIsProcessTrusted() else { stop(); return Unmanaged.passUnretained(event) }
            if let t = tap { CGEvent.tapEnable(tap: t, enable: true) }
            return Unmanaged.passUnretained(event)
        }
        guard let view, let w = view.window, w.isKeyWindow,
              let e = NSEvent(cgEvent: event), e.subtype.rawValue == 8 else { return Unmanaged.passUnretained(event) }
        let p = view.convert(w.mouseLocationOutsideOfEventStream, from: nil)
        guard view.bounds.contains(p), let name = KeyMap.action(forNXKeyType: (e.data1 & 0xFFFF_0000) >> 16) else {
            return Unmanaged.passUnretained(event)
        }
        guard view.takesMediaKeys else { return Unmanaged.passUnretained(event) }
        let down = ((e.data1 & 0xFF00) >> 8) == 0xA
        let repeated = e.data1 & 0x1 != 0
        // Volume and brightness step on while held, like on the device itself; the rest once per press.
        if down, !repeated || name.hasPrefix("vol") || name.hasPrefix("brightness") { view.sendAction(name) }
        return nil
    }
}
