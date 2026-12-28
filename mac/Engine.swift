// Hypermouse for macOS – the engine: catches mouse buttons, sends keys, runs macros/turbo/etc.
import Foundation
import AppKit
import IOKit.hid
import Carbon.HIToolbox

let kMarker: Int64 = 0x484D5345   // "HMSE": events we post ourselves

final class Dbg {
    static var on = false
    static let url = URL(fileURLWithPath: NSTemporaryDirectory()).appendingPathComponent("hypermouse-debug.log")
    static let q = DispatchQueue(label: "dbg")
    static func w(_ s: String) {
        guard on else { return }
        let line = "\(Date()) \(s)\n"
        q.async {
            if let h = try? FileHandle(forWritingTo: url) { h.seekToEndOfFile(); h.write(line.data(using: .utf8)!); try? h.close() }
            else { try? line.write(to: url, atomically: false, encoding: .utf8) }
        }
    }
}

// ---------- output ----------
enum Out {
    static let src = CGEventSource(stateID: .hidSystemState)
    static func post(_ e: CGEvent?) {
        guard let e = e else { return }
        e.setIntegerValueField(.eventSourceUserData, value: kMarker)
        e.post(tap: .cghidEventTap)
    }
    static func flags(_ mods: [String]) -> CGEventFlags {
        var f = CGEventFlags()
        for m in mods {
            switch m { case "C": f.insert(.maskControl); case "Shift": f.insert(.maskShift); case "Alt": f.insert(.maskAlternate)
            case "Super": f.insert(.maskCommand); default: break }
        }
        return f
    }
    static func media(_ key: Int32, _ down: Bool) {
        let data = Int((key << 16) | ((down ? 0xA : 0xB) << 8))
        let ev = NSEvent.otherEvent(with: .systemDefined, location: .zero, modifierFlags: NSEvent.ModifierFlags(rawValue: down ? 0xA00 : 0xB00),
                                    timestamp: 0, windowNumber: 0, context: nil, subtype: 8, data1: data, data2: -1)
        post(ev?.cgEvent)
    }
    static var mouseLoc: CGPoint { CGEvent(source: nil)?.location ?? .zero }
    static func mouse(_ btn: String, _ down: Bool, clicks: Int64 = 1) {
        let (t, b, n): (CGEventType, CGMouseButton, Int64) = {
            switch btn {
            case "BTN_LEFT": return (down ? .leftMouseDown : .leftMouseUp, .left, 0)
            case "BTN_RIGHT": return (down ? .rightMouseDown : .rightMouseUp, .right, 1)
            case "BTN_MIDDLE": return (down ? .otherMouseDown : .otherMouseUp, .center, 2)
            case "BTN_SIDE": return (down ? .otherMouseDown : .otherMouseUp, .center, 3)
            case "BTN_EXTRA": return (down ? .otherMouseDown : .otherMouseUp, .center, 4)
            default: return (down ? .otherMouseDown : .otherMouseUp, .center, Int64(Engine.buttonNumber(btn) ?? 2))
            }
        }()
        let e = CGEvent(mouseEventSource: src, mouseType: t, mouseCursorPosition: mouseLoc, mouseButton: b)
        e?.setIntegerValueField(.mouseEventButtonNumber, value: n)
        e?.setIntegerValueField(.mouseEventClickState, value: clicks)
        post(e)
    }
    // Shift, Ctrl, Alt or Cmd held down by a mouse button: everything you click and type meanwhile gets it too
    private static var held = [String: Int](), heldNow: UInt64 = 0
    private static let heldLock = NSLock()
    static var onHeld: ((Bool) -> Void)?
    static var heldFlags: UInt64 { heldLock.lock(); defer { heldLock.unlock() }; return heldNow }
    // which modifier it is, and which side of the keyboard
    static let own: [String: UInt64] = ["KEY_LEFTCTRL": 0x40001, "KEY_RIGHTCTRL": 0x42000, "KEY_LEFTSHIFT": 0x20002, "KEY_RIGHTSHIFT": 0x20004,
        "KEY_LEFTALT": 0x80020, "KEY_RIGHTALT": 0x80040, "KEY_LEFTMETA": 0x100008, "KEY_RIGHTMETA": 0x100010]
    private static func hold(_ keys: [String], _ down: Bool) {
        heldLock.lock()
        for k in keys { held[k] = max(0, (held[k] ?? 0) + (down ? 1 : -1)) }
        heldNow = held.reduce(0) { $1.value > 0 ? $0 | (own[$1.key] ?? 0) : $0 }
        let any = heldNow != 0
        heldLock.unlock()
        onHeld?(any)
    }
    /// The combo is only modifiers ("KEY_LEFTSHIFT", "C-KEY_LEFTSHIFT")
    private static func onlyMods(_ mods: [String], _ k: String) -> [String]? { Keys.modifiers.contains(k) ? mods.compactMap { Keys.modKey[$0] } + [k] : nil }
    static func key(_ name: String, _ down: Bool, _ mods: [String]) {
        if name.hasPrefix("BTN_") { mouse(name, down); return }
        if let m = Keys.media[name] { media(m, down); return }
        guard let code = Keys.codes[name] else { return }
        let e = CGEvent(keyboardEventSource: src, virtualKey: code, keyDown: down)
        e?.flags = flags(mods)
        post(e)
    }
    private static func modifier(_ name: String, _ down: Bool) {
        guard let code = Keys.codes[name], let e = CGEvent(keyboardEventSource: src, virtualKey: code, keyDown: down) else { return }
        e.type = .flagsChanged; e.flags = CGEventFlags(rawValue: heldFlags)
        post(e)
    }
    static func comboDown(_ combo: String) {
        let (mods, k) = Keys.split(combo)
        if let ks = onlyMods(mods, k) { for m in ks { hold([m], true); modifier(m, true) }; return }
        var cur = [String]()
        for m in mods { cur.append(m); key(Keys.modKey[m] ?? "", true, cur) }
        key(k, true, mods)
    }
    static func comboUp(_ combo: String) {
        let (mods, k) = Keys.split(combo)
        if let ks = onlyMods(mods, k) { for m in ks.reversed() { hold([m], false); modifier(m, false) }; return }
        key(k, false, mods)
        var cur = mods
        for m in mods.reversed() { cur.removeLast(); key(Keys.modKey[m] ?? "", false, cur) }
    }
    static func tap(_ combo: String) { comboDown(combo); usleep(8000); comboUp(combo) }
    static func type(_ text: String) {
        for ch in text.replacingOccurrences(of: "\r", with: "") {
            if ch == "\n" { tap("KEY_ENTER"); continue }
            let u = Array(String(ch).utf16)
            for down in [true, false] {
                let e = CGEvent(keyboardEventSource: src, virtualKey: 0, keyDown: down)
                e?.keyboardSetUnicodeString(stringLength: u.count, unicodeString: u)
                post(e)
            }
            usleep(4000)
        }
    }
}

// ---------- keys that a mouse sends (budget/MMO mice): told apart from the real keyboard via IOHID ----------
final class Keypad {
    static let shared = Keypad()
    var manager: IOHIDManager?
    var status = "off"          // off | ok | denied
    var enabled = Set<String>()   // "vid:pid" of mouse keypads in use
    var disabled = Set<String>()  // switched off by the user
    var mouseIds = Set<String>()
    var onSeen: ((String, String) -> Void)?    // id, product name
    var onAuto: ((String) -> Void)?
    // A keyboard or receiver may also call itself a mouse. What is typed on it tells the two apart.
    var keyboards = Set<String>()                       // found to be real keyboards
    var onKeyboard: ((String) -> Void)?
    private var pressed = [String: Set<String>]()
    /// More keys than any mouse has, or ordinary typing.
    static func isKeyboard(_ keys: Set<String>) -> Bool {
        let letters = keys.filter { $0.count == 5 && $0.last!.isLetter }.count
        return keys.count > 20 || (letters >= 4 && keys.contains("KEY_SPACE") && (keys.contains("KEY_BACKSPACE") || keys.contains("KEY_ENTER")))
    }
    private let lock = NSLock()
    private var pending = [(name: String, down: Bool, t: Double)]()
    static let receivers: Set<String> = ["046d:c52b", "046d:c534", "046d:c548", "046d:c52f", "046d:c531", "046d:c539", "046d:c53a",
                                         "046d:c541", "046d:c545", "046d:c547"]
    // HID usage (page 7) -> Linux key name
    static let usage: [Int: String] = {
        var m = [Int: String]()
        let letters = Array("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        for (i, c) in letters.enumerated() { m[0x04 + i] = "KEY_\(c)" }
        for (i, c) in Array("1234567890").enumerated() { m[0x1E + i] = "KEY_\(c)" }
        let rest: [Int: String] = [0x28: "ENTER", 0x29: "ESC", 0x2A: "BACKSPACE", 0x2B: "TAB", 0x2C: "SPACE", 0x2D: "MINUS", 0x2E: "EQUAL",
            0x2F: "LEFTBRACE", 0x30: "RIGHTBRACE", 0x31: "BACKSLASH", 0x33: "SEMICOLON", 0x34: "APOSTROPHE", 0x35: "GRAVE", 0x36: "COMMA",
            0x37: "DOT", 0x38: "SLASH", 0x39: "CAPSLOCK", 0x49: "INSERT", 0x4A: "HOME", 0x4B: "PAGEUP", 0x4C: "DELETE", 0x4D: "END",
            0x4E: "PAGEDOWN", 0x4F: "RIGHT", 0x50: "LEFT", 0x51: "DOWN", 0x52: "UP", 0x53: "NUMLOCK", 0x54: "KPSLASH", 0x55: "KPASTERISK",
            0x56: "KPMINUS", 0x57: "KPPLUS", 0x58: "KPENTER", 0x62: "KP0", 0x63: "KPDOT", 0x64: "102ND", 0x67: "KPEQUAL"]
        for (k, v) in rest { m[k] = "KEY_" + v }
        for i in 0..<12 { m[0x3A + i] = "KEY_F\(i + 1)" }
        for i in 0..<9 { m[0x59 + i] = "KEY_KP\(i + 1)" }
        for i in 0..<12 { m[0x68 + i] = "KEY_F\(13 + i)" }
        return m
    }()
    static func id(_ dev: IOHIDDevice) -> String {
        let v = (IOHIDDeviceGetProperty(dev, kIOHIDVendorIDKey as CFString) as? Int) ?? 0
        let p = (IOHIDDeviceGetProperty(dev, kIOHIDProductIDKey as CFString) as? Int) ?? 0
        return String(format: "%04x:%04x", v, p)
    }
    static func product(_ dev: IOHIDDevice) -> String {
        (IOHIDDeviceGetProperty(dev, kIOHIDProductKey as CFString) as? String) ?? "USB"
    }

    func start() {
        let m = IOHIDManagerCreate(kCFAllocatorDefault, IOOptionBits(kIOHIDOptionsTypeNone))
        let match: [[String: Int]] = [[kIOHIDDeviceUsagePageKey: kHIDPage_GenericDesktop, kIOHIDDeviceUsageKey: kHIDUsage_GD_Keyboard],
                                      [kIOHIDDeviceUsagePageKey: kHIDPage_GenericDesktop, kIOHIDDeviceUsageKey: kHIDUsage_GD_Mouse]]
        IOHIDManagerSetDeviceMatchingMultiple(m, match as CFArray)
        let ctx = Unmanaged.passUnretained(self).toOpaque()
        IOHIDManagerRegisterDeviceMatchingCallback(m, { ctx, _, _, dev in
            let me = Unmanaged<Keypad>.fromOpaque(ctx!).takeUnretainedValue()
            if IOHIDDeviceConformsTo(dev, UInt32(kHIDPage_GenericDesktop), UInt32(kHIDUsage_GD_Mouse)) {
                let id = Keypad.id(dev)
                // Apple's own keyboard+trackpad share one ID – never treat those as a mouse keypad
                if !id.hasPrefix("05ac:") && !Keypad.receivers.contains(id) { me.lock.lock(); me.mouseIds.insert(id); me.lock.unlock() }
            }
        }, ctx)
        IOHIDManagerRegisterInputValueCallback(m, { ctx, _, _, value in
            let me = Unmanaged<Keypad>.fromOpaque(ctx!).takeUnretainedValue()
            me.value(value)
        }, ctx)
        IOHIDManagerScheduleWithRunLoop(m, CFRunLoopGetMain(), CFRunLoopMode.defaultMode.rawValue)
        let r = IOHIDManagerOpen(m, IOOptionBits(kIOHIDOptionsTypeNone))
        status = r == kIOReturnSuccess ? "ok" : "denied"
        manager = m
        Dbg.w("iohid open \(r) -> \(status)")
    }
    private func value(_ v: IOHIDValue) {
        let el = IOHIDValueGetElement(v)
        guard IOHIDElementGetUsagePage(el) == UInt32(kHIDPage_KeyboardOrKeypad) else { return }
        let usage = Int(IOHIDElementGetUsage(el))
        guard let name = Keypad.usage[usage] else { return }
        let dev = IOHIDElementGetDevice(el)
        let id = Keypad.id(dev)
        let down = IOHIDValueGetIntegerValue(v) != 0
        lock.lock()
        var found = false
        if down, mouseIds.contains(id) || enabled.contains(id), !keyboards.contains(id) {
            pressed[id, default: []].insert(name)
            if Keypad.isKeyboard(pressed[id]!) { keyboards.insert(id); pressed[id] = nil; enabled.remove(id); pending.removeAll(); found = true }
        }
        if found { let cb = onKeyboard; DispatchQueue.main.async { cb?(id) } }
        if down, !keyboards.contains(id), !enabled.contains(id), !disabled.contains(id), mouseIds.contains(id) {
            enabled.insert(id); let cb = onAuto; lock.unlock(); DispatchQueue.main.async { cb?(id) }; lock.lock()
        }
        let use = enabled.contains(id)
        if use { pending.append((name, down, CFAbsoluteTimeGetCurrent())); if pending.count > 64 { pending.removeFirst(16) } }
        lock.unlock()
        if down { let p = Keypad.product(dev); DispatchQueue.main.async { self.onSeen?(id, p) } }
        Dbg.w("hid \(id) \(name) \(down) use=\(use)")
    }
    /// Did this key event come from a mouse keypad? Waits a moment for IOHID, which may arrive a little later.
    func fromMouse(_ name: String, _ down: Bool) -> Bool {
        guard status == "ok" else { return false }
        for _ in 0..<12 {
            lock.lock()
            let now = CFAbsoluteTimeGetCurrent()
            pending.removeAll { now - $0.t > 0.25 }
            if let i = pending.firstIndex(where: { $0.name == name && $0.down == down }) { pending.remove(at: i); lock.unlock(); return true }
            let any = !enabled.isEmpty
            lock.unlock()
            if !any { return false }
            usleep(1500)
        }
        return false
    }
}

final class Running { let kind: String; let value: Any?; var stop = false; var holdFired = false
    init(_ k: String, _ v: Any?) { kind = k; value = v } }

enum Engine {
    static var enabled = true
    static var allowInjected = false
    static var onSeen: ((String) -> Void)?               // button pressed (for the GUI)
    static var onProfile: ((Dict?, AppId?) -> Void)?
    static var onNextProfile: (() -> Void)?
    static var active: Int?                              // index into Model.profiles
    static var activeApp: AppId?
    static var selfFront = false
    static var selfTestProfile: Int?   // --selftest: this profile applies even in Hypermouse's own window
    private static var shiftHeld = false
    private static var held = [String: Running]()
    private static var toggled = Set<String>()
    private static var loops = [String: Running]()       // macros that repeat until the next press
    private static let gate = NSLock()
    private static let work = DispatchQueue(label: "hypermouse.actions")
    private static var tap: CFMachPort?, modTap: CFMachPort?      // modTap: only on while a mouse button holds down Shift, Ctrl …

    static func buttonNumber(_ btn: String) -> Int? {
        switch btn { case "BTN_MIDDLE": return 2; case "BTN_SIDE": return 3; case "BTN_EXTRA": return 4
        case "BTN_FORWARD": return 5; case "BTN_BACK": return 6; case "BTN_TASK": return 7
        default: return btn.hasPrefix("BTN_") ? Int(btn.dropFirst(4)).map { $0 - 1 } : nil }
    }
    static func source(button n: Int64) -> String {
        switch n { case 2: return "BTN_MIDDLE"; case 3: return "BTN_SIDE"; case 4: return "BTN_EXTRA"
        case 5: return "BTN_FORWARD"; case 6: return "BTN_BACK"; case 7: return "BTN_TASK"; default: return "BTN_\(n + 1)" }
    }

    static func accessibilityOK(prompt: Bool) -> Bool {
        AXIsProcessTrustedWithOptions([kAXTrustedCheckOptionPrompt.takeUnretainedValue() as String: prompt] as CFDictionary)
    }

    @discardableResult
    static func start() -> Bool {
        let mask: CGEventMask = (1 << CGEventType.otherMouseDown.rawValue) | (1 << CGEventType.otherMouseUp.rawValue) |
            (1 << CGEventType.scrollWheel.rawValue) | (1 << CGEventType.keyDown.rawValue) | (1 << CGEventType.keyUp.rawValue)
        guard let t = CGEvent.tapCreate(tap: .cgSessionEventTap, place: .headInsertEventTap, options: .defaultTap, eventsOfInterest: mask,
                                        callback: { _, type, ev, _ in Engine.handle(type, ev) }, userInfo: nil) else {
            Dbg.w("tapCreate failed (no Accessibility permission)"); return false
        }
        tap = t
        var clicks: CGEventMask = 0
        for x in [CGEventType.leftMouseDown, .leftMouseUp, .leftMouseDragged, .rightMouseDown, .rightMouseUp, .rightMouseDragged, .otherMouseDown, .otherMouseUp,
                  .otherMouseDragged, .scrollWheel, .keyDown, .keyUp, .flagsChanged] { clicks |= 1 << x.rawValue }
        modTap = CGEvent.tapCreate(tap: .cgSessionEventTap, place: .headInsertEventTap, options: .defaultTap, eventsOfInterest: clicks, callback: { _, type, ev, _ in
            if type == .tapDisabledByTimeout || type == .tapDisabledByUserInput { if Out.heldFlags != 0 { Engine.modifiers(true) } }
            else if ev.getIntegerValueField(.eventSourceUserData) != kMarker { ev.flags = CGEventFlags(rawValue: ev.flags.rawValue | Out.heldFlags) }
            return Unmanaged.passUnretained(ev)
        }, userInfo: nil)
        if let m = modTap { CGEvent.tapEnable(tap: m, enable: false) }
        Out.onHeld = { modifiers($0) }
        let th = Thread {
            let rl = CFRunLoopGetCurrent()
            CFRunLoopAddSource(rl, CFMachPortCreateRunLoopSource(kCFAllocatorDefault, t, 0), .commonModes)
            if let m = modTap { CFRunLoopAddSource(rl, CFMachPortCreateRunLoopSource(kCFAllocatorDefault, m, 0), .commonModes); CGEvent.tapEnable(tap: m, enable: Out.heldFlags != 0) }
            CGEvent.tapEnable(tap: t, enable: true)
            CFRunLoopRun()
        }
        th.qualityOfService = .userInteractive; th.name = "event tap"; th.start()
        NSWorkspace.shared.notificationCenter.addObserver(forName: NSWorkspace.didActivateApplicationNotification, object: nil, queue: .main) { n in
            if let app = n.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication { frontChanged(app) }
        }
        if let app = NSWorkspace.shared.frontmostApplication { frontChanged(app) }
        Dbg.w("engine started")
        return true
    }
    static var running: Bool { tap != nil }
    static func modifiers(_ on: Bool) { if let m = modTap { CGEvent.tapEnable(tap: m, enable: on) } }

    static func frontChanged(_ app: NSRunningApplication) {
        let id = AppId(name: app.localizedName, bundle: app.bundleIdentifier, exe: app.executableURL?.lastPathComponent)
        let me = app.processIdentifier == ProcessInfo.processInfo.processIdentifier
        Dbg.w("front \(id.name ?? "?") \(id.bundle ?? "")")
        releaseAll()
        gate.lock()
        selfFront = me
        if !me { activeApp = id }
        // in Hypermouse's own window the buttons only light up and do nothing else
        let idx = me ? selfTestProfile : Model.profileIndex(for: id)
        let changed = idx != active
        active = idx; shiftHeld = false
        gate.unlock()
        if changed || !me { onProfile?(idx.map { Model.profiles[$0] }, me ? nil : id) }
    }
    static func reload() {
        releaseAll()
        gate.lock(); active = selfFront ? selfTestProfile : Model.profileIndex(for: activeApp); shiftHeld = false; gate.unlock()
    }

    private static func handle(_ type: CGEventType, _ ev: CGEvent) -> Unmanaged<CGEvent>? {
        if type == .tapDisabledByTimeout || type == .tapDisabledByUserInput {
            if let t = tap { CGEvent.tapEnable(tap: t, enable: true) }
            return Unmanaged.passUnretained(ev)
        }
        if ev.getIntegerValueField(.eventSourceUserData) == kMarker { return Unmanaged.passUnretained(ev) }
        var src: String?, down = true, wheel = false
        switch type {
        case .otherMouseDown, .otherMouseUp:
            src = source(button: ev.getIntegerValueField(.mouseEventButtonNumber)); down = type == .otherMouseDown
        case .scrollWheel:
            // only real mouse wheels (not trackpad / Magic Mouse swipes)
            if ev.getIntegerValueField(.scrollWheelEventIsContinuous) != 0 { return Unmanaged.passUnretained(ev) }
            let dy = ev.getIntegerValueField(.scrollWheelEventDeltaAxis1), dx = ev.getIntegerValueField(.scrollWheelEventDeltaAxis2)
            if dy != 0 { src = dy > 0 ? "XUpScroll" : "XDownScroll" } else if dx != 0 { src = dx > 0 ? "XLeftScroll" : "XRightScroll" }
            wheel = true
        case .keyDown, .keyUp:
            if ev.getIntegerValueField(.keyboardEventAutorepeat) != 0 {
                gate.lock(); let h = held.keys.contains(Keys.names[UInt16(ev.getIntegerValueField(.keyboardEventKeycode))] ?? "-"); gate.unlock()
                return h ? nil : Unmanaged.passUnretained(ev)
            }
            guard let name = Keys.names[UInt16(ev.getIntegerValueField(.keyboardEventKeycode))] else { return Unmanaged.passUnretained(ev) }
            down = type == .keyDown
            gate.lock(); let wasHeld = held[name] != nil; gate.unlock()
            if !down && wasHeld { src = name }
            else if Keypad.shared.fromMouse(name, down) { src = name }
        default: break
        }
        guard let s = src else { return Unmanaged.passUnretained(ev) }
        var handled: Bool
        if wheel { handled = onSource(s, true); if handled { _ = onSource(s, false) } } else { handled = onSource(s, down) }
        return handled ? nil : Unmanaged.passUnretained(ev)
    }

    /// -> true = swallow the event
    static func onSource(_ src: String, _ down: Bool) -> Bool {
        if down { DispatchQueue.main.async { onSeen?(src) } }
        guard enabled else { return false }
        var r: Running
        gate.lock()
        if !down {
            guard let h = held.removeValue(forKey: src) else { gate.unlock(); return false }
            r = h
        } else {
            if held[src] != nil { gate.unlock(); return true }
            guard let i = active, i < Model.profiles.count else { gate.unlock(); return false }
            let p = Model.profiles[i]
            if let hs = J.s(p["shift_btn"]), hs == src { shiftHeld = true; held[src] = Running("shift", nil); gate.unlock(); return true }
            let v = (p[shiftHeld ? "binds_shift" : "binds"] as? Dict)?[src]
            guard let t = J.type(v) else { gate.unlock(); return false }
            r = Running(t, v); held[src] = r
        }
        gate.unlock()
        Dbg.w("source \(src) \(down) -> \(r.kind)")
        if down { press(src, r) } else { release(src, r) }
        return true
    }

    private static func simpleCombo(_ v: Any?, _ src: String) -> String? {
        if J.s(v) == "self" { return src }
        if let s = J.s(v) { return s }
        guard let d = v as? Dict else { return nil }
        if J.s(d["type"]) == "action" { return Model.action(J.s(d["id"]))?.2 }
        if J.s(d["type"]) == "click" { return Model.click(J.s(d["click"]))?.2 }
        return nil
    }
    private static func pressSimple(_ v: Any?, _ src: String) {
        guard let c = simpleCombo(v, src) else { return }
        if J.s((v as? Dict)?["click"]) == "double" { Out.mouse(c, true); Out.mouse(c, false); usleep(30000); Out.mouse(c, true, clicks: 2); Out.mouse(c, false, clicks: 2); return }
        Out.comboDown(c)
    }
    private static func releaseSimple(_ v: Any?, _ src: String) {
        if J.s((v as? Dict)?["click"]) == "double" { return }
        if let c = simpleCombo(v, src) { Out.comboUp(c) }
    }

    private static func nap(_ r: Running, _ ms: Int) {   // a pause that ends at once when the macro is stopped
        let end = CFAbsoluteTimeGetCurrent() + Double(min(ms, 5000)) / 1000
        while !r.stop { let left = end - CFAbsoluteTimeGetCurrent(); if left <= 0 { return }; usleep(useconds_t(min(left, 0.02) * 1_000_000)) }
    }
    private static func press(_ src: String, _ r: Running) {
        let d = r.value as? Dict ?? [:]
        switch r.kind {
        case "key", "action", "click": work.async { pressSimple(r.value, src) }
        case "text": let tx = J.s(d["text"]) ?? ""; work.async { Out.type(tx) }
        case "toggle":
            guard let combo = J.s(d["key"]), !combo.isEmpty else { break }
            let id = src + "|" + combo
            gate.lock(); let on = toggled.contains(id); if on { toggled.remove(id) } else { toggled.insert(id) }; gate.unlock()
            work.async { on ? Out.comboUp(combo) : Out.comboDown(combo) }
        case "nextprofile": DispatchQueue.main.async { onNextProfile?() }
        case "script":
            guard let cmd = J.s(d["command"]), !cmd.isEmpty else { break }
            work.async { let p = Process(); p.executableURL = URL(fileURLWithPath: "/bin/zsh"); p.arguments = ["-c", cmd]; try? p.run() }
        case "macro":
            let steps = ((d["steps"] as? [Any]) ?? []).compactMap { J.s($0) }
            let delays = d["delays"] as? [Any]; let delay = J.n(d["delay"], 0)
            guard !steps.isEmpty else { break }
            let hold = max(8, min(5000, J.n(d["hold"], 0))), gap = max(10, min(5000, J.n(d["gap"], 0)))
            let round: (Running) -> Void = { run in
                for (j, st) in steps.enumerated() {
                    if j > 0 { nap(run, delays != nil && j - 1 < delays!.count ? J.n(delays![j - 1], delay) : delay) }
                    if run.stop { return }
                    Out.comboDown(st); nap(run, hold); Out.comboUp(st)
                }
            }
            if !J.b(d["repeat"], false) { let once = Running("macro", nil); work.async { round(once) }; break }
            let id = src + "|" + (shiftHeld ? "shift" : "")
            let loop = Running("macro", nil)
            gate.lock()
            if let old = loops.removeValue(forKey: id) { old.stop = true; gate.unlock(); break }
            loops[id] = loop
            gate.unlock()
            Thread.detachNewThread { while !loop.stop { round(loop); nap(loop, gap) } }
        case "turbo":
            guard let combo = J.s(d["key"]), !combo.isEmpty else { break }
            let rate = max(1, min(30, J.n(d["rate"], 10)))
            Thread.detachNewThread {
                let t0 = CFAbsoluteTimeGetCurrent(); var n = 0
                while !r.stop {
                    Out.comboDown(combo); usleep(useconds_t(min(15, 400 / rate) * 1000)); Out.comboUp(combo); n += 1
                    while !r.stop && CFAbsoluteTimeGetCurrent() - t0 < Double(n) / Double(rate) { usleep(5000) }
                }
            }
        case "taphold":
            let ms = max(50, J.n(d["ms"], 300)); let hold = d["hold"]
            Thread.detachNewThread {
                let t0 = CFAbsoluteTimeGetCurrent()
                while !r.stop && CFAbsoluteTimeGetCurrent() - t0 < Double(ms) / 1000 { usleep(5000) }
                gate.lock(); if r.stop { gate.unlock(); return }; r.holdFired = true; gate.unlock()
                work.async { pressSimple(hold, src) }
            }
        default: break
        }
    }
    private static func release(_ src: String, _ r: Running) {
        let d = r.value as? Dict ?? [:]
        switch r.kind {
        case "shift": gate.lock(); shiftHeld = false; gate.unlock()
        case "key", "action", "click": work.async { releaseSimple(r.value, src) }
        case "turbo": r.stop = true
        case "taphold":
            gate.lock(); r.stop = true; let fired = r.holdFired; gate.unlock()
            let hold = d["hold"], tap = d["tap"]
            if fired { work.async { releaseSimple(hold, src) } }
            else { work.async { pressSimple(tap, src); usleep(10000); releaseSimple(tap, src) } }
        default: break
        }
    }
    static func releaseAll() {
        gate.lock()
        let hs = held; held.removeAll(); let tg = toggled; toggled.removeAll(); shiftHeld = false
        for l in loops.values { l.stop = true }; loops.removeAll()
        gate.unlock()
        for (src, r) in hs {
            r.stop = true
            if r.kind == "taphold" { if r.holdFired { let h = (r.value as? Dict)?["hold"]; work.async { releaseSimple(h, src) } } }
            else if r.kind != "turbo" { release(src, r) }
        }
        for id in tg { let c = String(id[id.index(after: id.firstIndex(of: "|")!)...]); work.async { Out.comboUp(c) } }
    }
}

// ---------- emergency stop shortcut ----------
enum Hotkey {
    static var ref: EventHotKeyRef?
    static var handler: EventHandlerRef?
    static var action: (() -> Void)?
    static func register(_ combo: String?) {
        if let r = ref { UnregisterEventHotKey(r); ref = nil }
        guard let combo = combo, !combo.isEmpty else { return }
        let (mods, k) = Keys.split(combo)
        guard let code = Keys.codes[k] else { return }
        var m: UInt32 = 0
        for x in mods { switch x { case "C": m |= UInt32(controlKey); case "Shift": m |= UInt32(shiftKey)
            case "Alt": m |= UInt32(optionKey); case "Super": m |= UInt32(cmdKey); default: break } }
        if handler == nil {
            var spec = EventTypeSpec(eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyPressed))
            InstallEventHandler(GetApplicationEventTarget(), { _, _, _ in DispatchQueue.main.async { Hotkey.action?() }; return noErr }, 1, &spec, nil, &handler)
        }
        RegisterEventHotKey(UInt32(code), m, EventHotKeyID(signature: OSType(0x484D5345), id: 1), GetApplicationEventTarget(), 0, &ref)
    }
}
