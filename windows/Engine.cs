// Hypermouse for Windows – the engine: catches mouse buttons, sends keys, runs macros/turbo/etc.
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

static class Native {
    public const int WH_MOUSE_LL = 14;
    public delegate IntPtr HookProc(int code, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll", SetLastError = true)] public static extern IntPtr SetWindowsHookEx(int id, HookProc fn, IntPtr mod, uint thread);
    [DllImport("user32.dll")] public static extern bool UnhookWindowsHookEx(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr CallNextHookEx(IntPtr h, int code, IntPtr w, IntPtr l);
    [DllImport("kernel32.dll")] public static extern IntPtr GetModuleHandle(string name);
    [StructLayout(LayoutKind.Sequential)] public struct POINT { public int x, y; }
    [StructLayout(LayoutKind.Sequential)] public struct MSLLHOOKSTRUCT { public POINT pt; public uint mouseData, flags, time; public IntPtr extra; }

    [StructLayout(LayoutKind.Sequential)] public struct MOUSEINPUT { public int dx, dy; public uint mouseData, dwFlags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort wVk, wScan; public uint dwFlags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Explicit)] public struct InputUnion { [FieldOffset(0)] public MOUSEINPUT mi; [FieldOffset(0)] public KEYBDINPUT ki; }
    [StructLayout(LayoutKind.Sequential)] public struct INPUT { public uint type; public InputUnion u; }
    [DllImport("user32.dll", SetLastError = true)] public static extern uint SendInput(uint n, INPUT[] inputs, int size);
    [DllImport("user32.dll")] public static extern bool LockWorkStation();

    public delegate void WinEventProc(IntPtr hook, uint ev, IntPtr hwnd, int obj, int child, uint thread, uint time);
    [DllImport("user32.dll")] public static extern IntPtr SetWinEventHook(uint min, uint max, IntPtr mod, WinEventProc fn, uint pid, uint tid, uint flags);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hwnd, out uint pid);
    [DllImport("kernel32.dll")] public static extern IntPtr OpenProcess(uint access, bool inherit, uint pid);
    [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr h);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] public static extern bool QueryFullProcessImageName(IntPtr h, uint flags, StringBuilder name, ref uint size);
    [DllImport("user32.dll")] public static extern short GetKeyState(int vk);
    [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int vk);
    [DllImport("user32.dll")] public static extern bool RegisterHotKey(IntPtr hwnd, int id, uint mods, uint vk);
    [DllImport("user32.dll")] public static extern bool UnregisterHotKey(IntPtr hwnd, int id);
    [DllImport("dwmapi.dll")] public static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int value, int size);

    public static string ExeOf(IntPtr hwnd) {
        uint pid; GetWindowThreadProcessId(hwnd, out pid);
        if (pid == 0) return null;
        IntPtr h = OpenProcess(0x1000, false, pid);  // PROCESS_QUERY_LIMITED_INFORMATION
        if (h == IntPtr.Zero) return null;
        try {
            var sb = new StringBuilder(1024); uint n = 1024;
            return QueryFullProcessImageName(h, 0, sb, ref n) ? Path.GetFileName(sb.ToString()) : null;
        } finally { CloseHandle(h); }
    }
}

// Sends keys and mouse buttons.
static class Out {
    const uint KEYUP = 0x2, SCANCODE = 0x8, EXTENDED = 0x1, UNICODE = 0x4;
    static void Send(Native.INPUT[] a) { if (a.Length > 0) Native.SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(Native.INPUT))); }
    static Native.INPUT Key(KeyDef k, bool up) {
        var i = new Native.INPUT { type = 1 };
        if (k.VkOnly) { i.u.ki.wVk = k.Vk; i.u.ki.dwFlags = (up ? KEYUP : 0) | EXTENDED; }
        else {
            i.u.ki.wVk = 0; i.u.ki.wScan = k.Sc;
            i.u.ki.dwFlags = SCANCODE | (k.Ext ? EXTENDED : 0) | (up ? KEYUP : 0);
        }
        return i;
    }
    static Native.INPUT Mouse(string btn, bool up) {
        var i = new Native.INPUT { type = 0 };
        uint f = 0, data = 0;
        switch (btn) {
            case "BTN_LEFT": f = up ? 0x4u : 0x2u; break;
            case "BTN_RIGHT": f = up ? 0x10u : 0x8u; break;
            case "BTN_MIDDLE": f = up ? 0x40u : 0x20u; break;
            case "BTN_SIDE": f = up ? 0x100u : 0x80u; data = 1; break;
            case "BTN_EXTRA": f = up ? 0x100u : 0x80u; data = 2; break;
        }
        i.u.mi.dwFlags = f; i.u.mi.mouseData = data; i.u.mi.extra = Engine.Marker;
        return i;
    }
    public static void Down(string name) {
        if (name.StartsWith("BTN_")) { Send(new[] { Mouse(name, false) }); return; }
        KeyDef k; if (Keys2.ByName.TryGetValue(name, out k)) Send(new[] { Key(k, false) });
    }
    public static void Up(string name) {
        if (name.StartsWith("BTN_")) { Send(new[] { Mouse(name, true) }); return; }
        KeyDef k; if (Keys2.ByName.TryGetValue(name, out k)) Send(new[] { Key(k, true) });
    }
    public static void ComboDown(string combo) {
        if (combo == "Super-KEY_L") return;  // Windows does not allow sending Win+L – handled as LockWorkStation
        foreach (var k in Keys2.ComboKeys(combo)) Down(k);
    }
    public static void ComboUp(string combo) {
        if (combo == "Super-KEY_L") { Native.LockWorkStation(); return; }
        var ks = Keys2.ComboKeys(combo); ks.Reverse();
        foreach (var k in ks) Up(k);
    }
    public static void Tap(string combo) { ComboDown(combo); Thread.Sleep(8); ComboUp(combo); }
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern short VkKeyScanExW(char c, IntPtr layout);
    [DllImport("user32.dll")] static extern uint MapVirtualKeyExW(uint code, uint how, IntPtr layout);
    [DllImport("user32.dll")] static extern IntPtr GetKeyboardLayout(uint thread);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, IntPtr pid);
    [DllImport("user32.dll")] static extern short GetKeyState(int vk);
    /// <summary>The key that writes this character on the keyboard you have, with Shift if it takes that. Null when no single key does.
    /// Characters sent without a key can overtake each other in programs that are slow to read them (the new Notepad).</summary>
    static Native.INPUT[] Pressed(char ch) {
        var lay = GetKeyboardLayout(GetWindowThreadProcessId(GetForegroundWindow(), IntPtr.Zero)); short k = VkKeyScanExW(ch, lay); if (k == -1) return null;
        uint vk = (uint)(k & 0xff); int mods = (k >> 8) & 0xff; if (mods > 1) return null; if ((MapVirtualKeyExW(vk, 2, lay) & 0x80000000) != 0) return null; uint sc = MapVirtualKeyExW(vk, 0, lay); if (sc == 0) return null;
        bool shift = mods == 1; if (char.ToUpper(ch) != char.ToLower(ch) && (GetKeyState(0x14) & 1) != 0) shift = !shift;
        var l = new List<Native.INPUT>(); Action<ushort, ushort, bool> add = (v, s, up) => { var i = new Native.INPUT { type = 1 }; i.u.ki.wVk = v; i.u.ki.wScan = s; i.u.ki.dwFlags = up ? KEYUP : 0; l.Add(i); };
        if (shift) add(0x10, 0x2A, false); add((ushort)vk, (ushort)sc, false); add((ushort)vk, (ushort)sc, true); if (shift) add(0x10, 0x2A, true); return l.ToArray();
    }
    public static void Type(string text) {
        foreach (char ch in text.Replace("\r", "")) {
            if (ch == '\n') { Tap("KEY_ENTER"); continue; }
            var a = Pressed(ch); bool real = a != null;
            if (!real) { a = new Native.INPUT[2]; for (int j = 0; j < 2; j++) { a[j].type = 1; a[j].u.ki.wScan = ch; a[j].u.ki.dwFlags = UNICODE | (j == 1 ? KEYUP : 0); } }
            if (real && a.Length == 4) foreach (var one in a) { Send(new[] { one }); Thread.Sleep(one.u.ki.wVk == 0x10 ? 28 : 12); }      // Shift has to be down before the key comes
            else { Send(a); Thread.Sleep(real ? 12 : 34); }
        }
    }
}

// The free Interception driver (oblitum/Interception) lets us tell an MMO mouse's side keypad apart from
// the real keyboard. Optional: without interception.dll + driver, only normal mouse buttons are used.
static class Intercept {
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] public delegate int Predicate(int device);
    [StructLayout(LayoutKind.Sequential)] public struct KeyStroke { public ushort code, state; public uint information; }
    [DllImport("interception.dll", CallingConvention = CallingConvention.Cdecl)] static extern IntPtr interception_create_context();
    [DllImport("interception.dll", CallingConvention = CallingConvention.Cdecl)] static extern void interception_destroy_context(IntPtr ctx);
    [DllImport("interception.dll", CallingConvention = CallingConvention.Cdecl)] static extern void interception_set_filter(IntPtr ctx, Predicate p, ushort filter);
    [DllImport("interception.dll", CallingConvention = CallingConvention.Cdecl)] static extern int interception_wait_with_timeout(IntPtr ctx, uint ms);
    [DllImport("interception.dll", CallingConvention = CallingConvention.Cdecl)] static extern int interception_receive(IntPtr ctx, int dev, ref KeyStroke s, uint n);
    [DllImport("interception.dll", CallingConvention = CallingConvention.Cdecl)] static extern int interception_send(IntPtr ctx, int dev, ref KeyStroke s, uint n);
    [DllImport("interception.dll", CallingConvention = CallingConvention.Cdecl, CharSet = CharSet.Unicode)]
    static extern uint interception_get_hardware_id(IntPtr ctx, int dev, StringBuilder buf, uint size);

    static IntPtr ctx = IntPtr.Zero;
    static Predicate keyboards = d => (d >= 1 && d <= 10) ? 1 : 0;  // kept alive (used by native code)
    static volatile bool running;
    public static string Status = "missing";   // missing | nodriver | ok
    public static readonly HashSet<string> Enabled = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
    public static Action<string> DeviceSeen;
    public static Action<string> AutoEnabled;
    // A keyboard or receiver may also call itself a mouse. What is typed on it tells the two apart.
    public static readonly HashSet<string> Keyboards = new HashSet<string>(StringComparer.OrdinalIgnoreCase);  // found to be real keyboards
    public static Action<string> KeyboardFound;
    static readonly Dictionary<string, HashSet<string>> pressed = new Dictionary<string, HashSet<string>>();
    /// More keys than any mouse has, or ordinary typing.
    public static bool IsKeyboard(ICollection<string> keys) {
        int letters = keys.Count(k => k.Length == 5 && k[4] >= 'A' && k[4] <= 'Z');
        return keys.Count > 20 || (letters >= 4 && keys.Contains("KEY_SPACE") && (keys.Contains("KEY_BACKSPACE") || keys.Contains("KEY_ENTER")));
    }
    // Only devices that belong to a mouse: same maker and model number as something that has moved the pointer.
    public static bool OfMouse(string id) { var vp = VidPid(id); return vp != null && !Keyboards.Contains(id) && Mice.Is(vp); }
    public static volatile bool Replugged;       // something was plugged in or out: ask for the names again
    static void Judge(string id, string key) {
        HashSet<string> s;
        if (Keyboards.Contains(id)) return;
        if (!pressed.TryGetValue(id, out s)) pressed[id] = s = new HashSet<string>();
        if (!s.Add(key) || !IsKeyboard(s)) return;
        Keyboards.Add(id); pressed.Remove(id);
        if (Enabled.Remove(id)) Engine.ReleaseAll();
        Dbg.W("keyboard, not a mouse: " + id);
        if (KeyboardFound != null) KeyboardFound(id);
    }
    public static readonly HashSet<string> Disabled = new HashSet<string>(StringComparer.OrdinalIgnoreCase);   // switched off by the user
    public static string VidPid(string id) {
        // USB: VID_1532&PID_00A8, Bluetooth: VID&00021532_PID&00A8 or VID&021532_PID&00A8
        var m = System.Text.RegularExpressions.Regex.Match(id.ToUpperInvariant(), "VID[_&](?:[0-9A-F]{4}|[0-9A-F]{2})?([0-9A-F]{4})[_&].*?PID[_&]([0-9A-F]{4})");
        return m.Success ? "VID_" + m.Groups[1].Value + "&PID_" + m.Groups[2].Value : null;
    }
    static readonly string[] receivers = { "VID_046D&PID_C52B", "VID_046D&PID_C534", "VID_046D&PID_C548", "VID_046D&PID_C52F", "VID_046D&PID_C531",
        "VID_046D&PID_C539", "VID_046D&PID_C53A", "VID_046D&PID_C541", "VID_046D&PID_C545", "VID_046D&PID_C547" };     // may also serve a real keyboard
    static readonly Dictionary<int, string> ids = new Dictionary<int, string>();

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr LoadLibrary(string path);
    public static string DllPath() {
        foreach (var d in new[] { AppDomain.CurrentDomain.BaseDirectory, Model.Dir }) {
            string f = Path.Combine(d, "interception.dll");
            if (File.Exists(f)) return f;
        }
        return null;
    }
    public static void Start() {
        string dll = DllPath();
        if (dll == null) { Status = "missing"; return; }
        LoadLibrary(dll);   // so [DllImport("interception.dll")] finds it wherever it is
        try { ctx = interception_create_context(); } catch (Exception) { Status = "missing"; return; }
        if (ctx == IntPtr.Zero) { Status = "nodriver"; Dbg.W("interception: no driver"); return; }
        Status = "ok"; running = true;
        // a keyboard device with the same VID/PID as a mouse is that mouse's button keypad -> switch it on by itself
        // (not wireless receivers that also serve a real keyboard)
        Dbg.W("interception ok, enabled: " + string.Join(", ", Enabled));
        interception_set_filter(ctx, keyboards, 0xFFFF);
        var t = new Thread(Loop) { IsBackground = true, Priority = ThreadPriority.Highest, Name = "interception" };
        t.Start();
    }
    public static void Stop() { running = false; }
    static string Id(int dev) {
        string s;
        if (ids.TryGetValue(dev, out s)) return s;
        var sb = new StringBuilder(500);
        uint n = interception_get_hardware_id(ctx, dev, sb, 1000);
        s = n > 0 ? sb.ToString() : "device" + dev;
        ids[dev] = s; return s;
    }
    static void Loop() {
        var st = new KeyStroke();
        while (running) {
            int dev = interception_wait_with_timeout(ctx, 60000);   // a key press wakes it at once
            if (dev <= 0) continue;
            if (interception_receive(ctx, dev, ref st, 1) <= 0) continue;
            bool handled = false;
            try {
                if (Replugged) { Replugged = false; ids.Clear(); }
                string id = Id(dev);
                Dbg.W("keypad " + id + " code " + st.code.ToString("X2") + " state " + st.state + " enabled " + Enabled.Contains(id));
                KeyDef pk;
                if ((st.state & 0x5) == 0 && Keys2.ByScan.TryGetValue(st.code | ((st.state & 0x2) != 0 ? 0x100 : 0), out pk) && !Keys2.Modifiers.Contains(pk.Name)) Judge(id, pk.Name);
                if (!OfMouse(id)) { interception_send(ctx, dev, ref st, 1); continue; }     // a keyboard: let it through, nothing more
                if (DeviceSeen != null && (st.state & 1) == 0) DeviceSeen(id);
                if (!Enabled.Contains(id) && !Disabled.Contains(id) && !receivers.Contains(VidPid(id))) {
                    Enabled.Add(id); if (AutoEnabled != null) AutoEnabled(id);
                }
                if (Enabled.Contains(id)) {
                    bool ext = (st.state & 0x2) != 0;
                    KeyDef k;
                    if ((st.state & 0x4) == 0 && Keys2.ByScan.TryGetValue(st.code | (ext ? 0x100 : 0), out k) && !Keys2.Modifiers.Contains(k.Name))
                        handled = Engine.OnSource(k.Name, (st.state & 1) == 0);
                }
            } catch (Exception) { handled = false; }   // never lose a keystroke because of a bug
            if (!handled) interception_send(ctx, dev, ref st, 1);
        }
        interception_destroy_context(ctx);
    }
    /// VID_1532&PID_00A8 -> "Razer (1532:00A8)"
    public static string Pretty(string vp) {
        string vid = vp.Substring(4, 4), v;
        var vendors = new Dictionary<string, string> { {"1532", "Razer"}, {"046D", "Logitech"}, {"1B1C", "Corsair"}, {"1038", "SteelSeries"},
            {"0B05", "ASUS"}, {"258A", "Redragon"}, {"1E7D", "ROCCAT"}, {"3367", "Endgame Gear"}, {"093A", "Pixart"} };
        return (vendors.TryGetValue(vid, out v) ? v : "USB") + " (" + vid + ":" + vp.Substring(13, 4) + ")";
    }
}

// What is a mouse? The one that moves the pointer. Many keyboards also call themselves a mouse, but they never do that.
// Windows tells which device a movement comes from (raw input). It is only asked for a moment at a time, so it costs nothing while you play.
static class Mice {
    [StructLayout(LayoutKind.Sequential)] struct RID { public ushort page, usage; public uint flags; public IntPtr target; }
    [DllImport("user32.dll", SetLastError = true)] static extern bool RegisterRawInputDevices(RID[] d, uint n, uint size);
    [DllImport("user32.dll")] static extern uint GetRawInputData(IntPtr h, uint cmd, byte[] data, ref uint size, uint header);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern uint GetRawInputDeviceInfo(IntPtr dev, uint cmd, StringBuilder data, ref uint size);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateFile(string f, uint access, uint share, IntPtr sec, uint how, uint flags, IntPtr t);
    [DllImport("hid.dll", CharSet = CharSet.Unicode)] static extern bool HidD_GetProductString(IntPtr h, StringBuilder s, int bytes);

    static volatile Dictionary<string, string> known = new Dictionary<string, string>();       // VID_…&PID_… -> name; replaced, never changed
    static readonly HashSet<IntPtr> done = new HashSet<IntPtr>();       // devices already looked at
    static readonly byte[] buf = new byte[256];
    static bool on;
    public static Dictionary<string, string> Known { get { return known; } }
    public static bool Is(string vp) { return known.ContainsKey(vp); }
    public static void Add(string vp, string name) { known = new Dictionary<string, string>(known) { { vp, name } }; }

    public static void Listen(IntPtr window, bool want) {
        if (want == on) return;
        done.Clear();
        var r = new[] { new RID { page = 1, usage = 2, flags = want ? 0x100u : 0x1u, target = want ? window : IntPtr.Zero } };      // INPUTSINK | REMOVE
        on = RegisterRawInputDevices(r, 1, (uint)Marshal.SizeOf(typeof(RID))) ? want : on;
        Dbg.W("listening for mice: " + on);
    }
    public static void Forget() { done.Clear(); }
    /// A WM_INPUT message. Returns the VID/PID of a mouse that has not been seen before.
    public static string Moved(IntPtr lParam) {
        uint n = (uint)buf.Length, head = (uint)(8 + 2 * IntPtr.Size);
        uint got = GetRawInputData(lParam, 0x10000003, buf, ref n, head);
        if (got == uint.MaxValue || got < head + 20 || BitConverter.ToUInt32(buf, 0) != 0) return null;
        var dev = new IntPtr(IntPtr.Size == 8 ? BitConverter.ToInt64(buf, 8) : BitConverter.ToInt32(buf, 8));
        if (dev == IntPtr.Zero || done.Contains(dev)) return null;                                       // made by a program, or known
        if (BitConverter.ToInt32(buf, (int)head + 12) == 0 && BitConverter.ToInt32(buf, (int)head + 16) == 0) return null;      // no movement
        done.Add(dev);
        uint len = 512; var sb = new StringBuilder(512);
        if (GetRawInputDeviceInfo(dev, 0x20000007, sb, ref len) == uint.MaxValue) return null;
        string path = sb.ToString(), vp = Intercept.VidPid(path);
        Dbg.W("moved the pointer: " + path);
        if (vp == null || Is(vp)) return null;
        Add(vp, Product(path) ?? Intercept.Pretty(vp));
        return vp;
    }
    static string Product(string path) {
        IntPtr h = CreateFile(path, 0, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
        if (h == new IntPtr(-1)) return null;
        try { var s = new StringBuilder(128); return HidD_GetProductString(h, s, 254) && s.ToString().Trim().Length > 2 ? s.ToString().Trim() : null; }
        catch (Exception) { return null; }
        finally { Native.CloseHandle(h); }
    }
}

// Razer's special buttons (DPI, profile, the thumb "sensitivity clutch") are no clicks: the mouse tells about them in a message of its own,
// report 4, with a number for each button held down. Only listened to, nothing is ever sent to the mouse.
static class RazerKeys {
    public static readonly string[][] Names = {
        new[]{"RZ_20", "DPI up button"}, new[]{"RZ_21", "DPI down button"}, new[]{"RZ_50", "Profile button"},
        new[]{"RZ_51", "Sensitivity button (thumb)"}, new[]{"RZ_52", "DPI button"}, new[]{"RZ_54", "Scroll mode button"} };
    [StructLayout(LayoutKind.Sequential)] struct IFACE { public int size; public Guid cls; public int flags; public IntPtr reserved; }
    [DllImport("hid.dll")] static extern void HidD_GetHidGuid(out Guid g);
    [DllImport("hid.dll")] static extern bool HidD_GetPreparsedData(IntPtr h, out IntPtr data);
    [DllImport("hid.dll")] static extern bool HidD_FreePreparsedData(IntPtr data);
    [DllImport("hid.dll")] static extern int HidP_GetCaps(IntPtr data, [Out] ushort[] caps);
    [DllImport("setupapi.dll", CharSet = CharSet.Unicode)] static extern IntPtr SetupDiGetClassDevs(ref Guid g, string e, IntPtr w, int flags);
    [DllImport("setupapi.dll")] static extern bool SetupDiEnumDeviceInterfaces(IntPtr set, IntPtr dev, ref Guid g, int i, ref IFACE d);
    [DllImport("setupapi.dll", CharSet = CharSet.Unicode)] static extern bool SetupDiGetDeviceInterfaceDetail(IntPtr set, ref IFACE d, IntPtr buf, int size, out int need, IntPtr info);
    [DllImport("setupapi.dll")] static extern bool SetupDiDestroyDeviceInfoList(IntPtr set);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr CreateFile(string f, uint access, uint share, IntPtr sec, uint how, uint flags, IntPtr t);
    [DllImport("kernel32.dll", SetLastError = true)] static extern bool ReadFile(IntPtr h, byte[] buf, int n, out int got, IntPtr o);

    static readonly HashSet<string> open = new HashSet<string>();        // channels already listened to
    static int looking;
    /// Looks for Razer mice in the background. Called at the start and when something is plugged in; one that is listened to is left alone.
    public static void Look() {
        if (Interlocked.Exchange(ref looking, 1) == 1) return;
        ThreadPool.QueueUserWorkItem(_ => {
            try { Thread.Sleep(700); looking = 0; foreach (var p in Paths()) Listen(p); }
            catch (Exception e) { looking = 0; Dbg.W("razer: " + e.Message); }
        });
    }
    static List<string> Paths() {
        var all = new List<string>(); Guid g; HidD_GetHidGuid(out g);
        IntPtr set = SetupDiGetClassDevs(ref g, null, IntPtr.Zero, 0x12);       // present, with an interface
        if (set == new IntPtr(-1)) return all;
        IntPtr buf = Marshal.AllocHGlobal(1024);
        try {
            var d = new IFACE { size = Marshal.SizeOf(typeof(IFACE)) };
            for (int i = 0; SetupDiEnumDeviceInterfaces(set, IntPtr.Zero, ref g, i, ref d); i++) {
                int need; Marshal.WriteInt32(buf, IntPtr.Size == 8 ? 8 : 6);
                if (!SetupDiGetDeviceInterfaceDetail(set, ref d, buf, 1024, out need, IntPtr.Zero)) continue;
                string p = Marshal.PtrToStringUni(new IntPtr(buf.ToInt64() + 4)), vp = Intercept.VidPid(p);
                if (vp != null && vp.StartsWith("VID_1532")) all.Add(p);
            }
        } finally { Marshal.FreeHGlobal(buf); SetupDiDestroyDeviceInfoList(set); }
        return all;
    }
    static void Listen(string path) {
        lock (open) if (open.Contains(path)) return;
        IntPtr h = CreateFile(path, 0, 3, IntPtr.Zero, 3, 0, IntPtr.Zero), data;       // look first, without reading
        if (h == new IntPtr(-1)) return;
        var caps = new ushort[32]; bool mine = false;
        if (HidD_GetPreparsedData(h, out data)) { mine = HidP_GetCaps(data, caps) == 0x110000 && caps[1] == 1 && caps[0] == 0 && caps[2] == 16; HidD_FreePreparsedData(data); }
        Native.CloseHandle(h);
        if (!mine) return;                                                     // a mouse, a keyboard, …
        h = CreateFile(path, 0x80000000, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
        Dbg.W("razer channel " + path + (h == new IntPtr(-1) ? " closed " + Marshal.GetLastWin32Error() : " open"));
        if (h == new IntPtr(-1)) return;
        lock (open) open.Add(path);
        new Thread(() => {                                                    // sleeps until a button is pressed
            var buf = new byte[16]; var down = new HashSet<byte>(); int got;
            while (ReadFile(h, buf, 16, out got, IntPtr.Zero)) {
                if (got < 2 || buf[0] != 4) continue;
                var now = new HashSet<byte>(buf.Skip(1).Take(got - 1).Where(b => Name(b) != null));
                foreach (var b in now) if (!down.Contains(b)) Tell(b, true);
                foreach (var b in down) if (!now.Contains(b)) Tell(b, false);
                down = now;
            }
            foreach (var b in down) Tell(b, false);                            // unplugged with a button held
            Native.CloseHandle(h); lock (open) open.Remove(path);
        }, 128 * 1024) { IsBackground = true, Priority = ThreadPriority.AboveNormal, Name = "razer" }.Start();
    }
    static string Name(byte b) { string id = "RZ_" + b.ToString("X2"); return Names.Any(n => n[0] == id) ? id : null; }
    static void Tell(byte b, bool d) { try { Engine.OnSource(Name(b), d); } catch (Exception e) { Dbg.W("razer: " + e.Message); } }
}

static class Dbg {
    public static string File_;   // set with --debug: %TEMP%\hypermouse-debug.log
    static readonly object g = new object();
    public static void W(string s) {
        if (File_ == null) return;
        lock (g) try { File.AppendAllText(File_, DateTime.Now.ToString("HH:mm:ss.fff") + " " + s + "\r\n"); } catch (Exception) { }
    }
}

class Running { public string Kind; public object Value; public volatile bool Stop; public bool HoldFired; }

static class Engine {
    public static readonly IntPtr Marker = new IntPtr(0x484D5345);  // "HMSE": our own injected mouse events
    public static volatile bool Enabled = true;
    public static bool AllowInjected;
    public static Action<string> ButtonSeen;       // src (for the GUI)
    public static Action<Dictionary<string, object>, string> ProfileChanged;   // new active profile, exe
    public static Action NextProfileRequested;
    public static Dictionary<string, object> Active;
    public static string ActiveExe = "";
    static bool shiftHeld;
    static readonly Dictionary<string, Running> held = new Dictionary<string, Running>();
    static readonly HashSet<string> toggled = new HashSet<string>();
    static readonly Dictionary<string, Running> loops = new Dictionary<string, Running>();   // macros that repeat until the next press
    static readonly BlockingCollection<Action> work = new BlockingCollection<Action>();
    static IntPtr hook = IntPtr.Zero, winHook = IntPtr.Zero;
    static Native.HookProc hookProc;
    static Native.WinEventProc winProc;
    static readonly object gate = new object();

    public static void Start() {
        var t = new Thread(() => { foreach (var a in work.GetConsumingEnumerable()) { try { a(); } catch (Exception) { } } }) { IsBackground = true, Name = "actions" };
        t.Start();
        hookProc = MouseHook;
        hook = Native.SetWindowsHookEx(Native.WH_MOUSE_LL, hookProc, Native.GetModuleHandle(null), 0);
        winProc = (h, e, hwnd, o, c, th, tm) => { UpdateForeground(hwnd); LookAgain(0); };
        // some switches pass through an empty window first, so a switch is looked at again a moment later; switches
        // that send no event at all are caught when you press a button (OnSource). In between nothing runs.
        again = new System.Threading.Timer(_ => {
            try { UpdateForeground(); } catch (Exception) { }
            int n = ++looks; if (n < 3) again.Change(n == 1 ? 700 : 2000, System.Threading.Timeout.Infinite);
        }, null, System.Threading.Timeout.Infinite, System.Threading.Timeout.Infinite);
        winHook = Native.SetWinEventHook(3, 3, IntPtr.Zero, winProc, 0, 0, 0);       // EVENT_SYSTEM_FOREGROUND, out of context
        winHook2 = Native.SetWinEventHook(0x17, 0x17, IntPtr.Zero, winProc, 0, 0, 0); // EVENT_SYSTEM_MINIMIZEEND
        UpdateForeground(); LookAgain(0);
    }
    static System.Threading.Timer again;
    static volatile int looks;
    static IntPtr winHook2 = IntPtr.Zero;
    static long seenHwnd;                       // the window ActiveExe was worked out from
    static void LookAgain(int done) { looks = done; again.Change(200, System.Threading.Timeout.Infinite); }
    public static void Shutdown() {
        ReleaseAll();
        if (hook != IntPtr.Zero) Native.UnhookWindowsHookEx(hook);
        Intercept.Stop();
    }

    public static void UpdateForeground() { UpdateForeground(IntPtr.Zero); }
    public static void UpdateForeground(IntPtr hwnd) {
        if (hwnd == IntPtr.Zero) hwnd = Native.GetForegroundWindow();
        string exe = Native.ExeOf(hwnd);
        if (string.IsNullOrEmpty(exe)) return;   // passing state during a switch – keep the current profile
        Interlocked.Exchange(ref seenHwnd, hwnd.ToInt64());
        if (exe == ActiveExe) return;
        Dbg.W("foreground " + exe);
        // in Hypermouse's own window the buttons only light up (so you can find them) and do nothing else
        bool self = exe.Equals("Hypermouse.exe", StringComparison.OrdinalIgnoreCase);
        Dictionary<string, object> p;
        lock (gate) {
            ActiveExe = exe;
            p = self ? null : Model.ProfileFor(exe);
            if (p == Active) return;
        }
        ReleaseAll();
        lock (gate) { Active = p; shiftHeld = false; }
        if (ProfileChanged != null) ProfileChanged(p, exe);
    }
    public static void Reload() {
        ReleaseAll();
        lock (gate) { Active = Model.ProfileFor(ActiveExe); shiftHeld = false; }
    }

    static IntPtr MouseHook(int code, IntPtr w, IntPtr l) {
        if (code >= 0) {
            var m = (Native.MSLLHOOKSTRUCT)Marshal.PtrToStructure(l, typeof(Native.MSLLHOOKSTRUCT));
            if (((m.flags & 1) == 0 || AllowInjected) && m.extra != Marker) {   // not injected (and never our own)
                int msg = w.ToInt32(); string src = null; bool down = true, wheel = false;
                short hi = (short)(m.mouseData >> 16);
                switch (msg) {
                    case 0x207: src = "BTN_MIDDLE"; break;
                    case 0x208: src = "BTN_MIDDLE"; down = false; break;
                    case 0x20B: src = hi == 1 ? "BTN_SIDE" : "BTN_EXTRA"; break;
                    case 0x20C: src = hi == 1 ? "BTN_SIDE" : "BTN_EXTRA"; down = false; break;
                    case 0x20A: src = hi > 0 ? "XUpScroll" : "XDownScroll"; wheel = true; break;
                    case 0x20E: src = hi > 0 ? "XRightScroll" : "XLeftScroll"; wheel = true; break;
                }
                if (src != null) {
                    bool handled;
                    try {
                        if (wheel) { handled = OnSource(src, true); if (handled) OnSource(src, false); }
                        else handled = OnSource(src, down);
                    } catch (Exception) { handled = false; }
                    if (handled) return new IntPtr(1);
                }
            }
        }
        return Native.CallNextHookEx(hook, code, w, l);
    }

    // Called from the mouse hook and the Interception thread. Must be quick. -> true = swallow the event
    public static bool OnSource(string src, bool down) {
        if (ButtonSeen != null && down) ButtonSeen(src);
        Dbg.W("source " + src + (down ? " down" : " up") + " enabled " + Enabled + " profile " + (Active != null ? Model.Name(Active) : "-"));
        if (!Enabled) return false;
        if (down && Native.GetForegroundWindow().ToInt64() != Interlocked.Read(ref seenHwnd)) UpdateForeground();
        Running r;
        lock (gate) {
            if (!down) {
                if (!held.TryGetValue(src, out r)) return false;
                held.Remove(src);
            } else {
                if (held.ContainsKey(src)) return true;   // key auto-repeat of a side button
                var p = Active;
                if (p == null) return false;
                string hs = J.S(J.Get(p, "shift_btn"));
                if (!string.IsNullOrEmpty(hs) && hs == src) {
                    shiftHeld = true;
                    held[src] = new Running { Kind = "shift" };
                    return true;
                }
                var binds = J.D(J.Get(p, shiftHeld ? "binds_shift" : "binds"));
                object v = J.Get(binds, src);
                string t = J.Type(v);
                if (t == null) return false;
                r = new Running { Kind = t, Value = v };
                held[src] = r;
            }
        }
        if (down) Press(src, r); else Release(src, r);
        return true;
    }

    static string SimpleCombo(object v, string src) {
        if (J.S(v) == "self") return src;
        if (J.S(v) != null) return J.S(v);
        var d = J.D(v);
        if (d == null) return null;
        string t = J.S(J.Get(d, "type"));
        if (t == "action") { var a = Model.Action(J.S(J.Get(d, "id"))); return a != null ? a[2] : null; }
        if (t == "click") { var c = Model.Click(J.S(J.Get(d, "click"))); return c != null ? c[2] : null; }
        return null;
    }
    static void PressSimple(object v, string src) {
        string c = SimpleCombo(v, src);
        if (c == null) return;
        var d = J.D(v);
        if (d != null && J.S(J.Get(d, "click")) == "double") { Out.Tap(c); Thread.Sleep(30); Out.Tap(c); return; }
        Out.ComboDown(c);
    }
    static void ReleaseSimple(object v, string src) {
        var d = J.D(v);
        if (d != null && J.S(J.Get(d, "click")) == "double") return;
        string c = SimpleCombo(v, src); if (c != null) Out.ComboUp(c);
    }

    [DllImport("winmm.dll")] static extern uint timeBeginPeriod(uint ms);
    [DllImport("winmm.dll")] static extern uint timeEndPeriod(uint ms);
    static void Nap(Running r, long ms) {   // a pause that ends at once when the macro is stopped
        var sw = Stopwatch.StartNew(); long left = Math.Min(ms, 5000);
        while (left > 0 && !r.Stop) { Thread.Sleep((int)Math.Min(left, 10)); left = Math.Min(ms, 5000) - sw.ElapsedMilliseconds; }
    }
    static void Press(string src, Running r) {
        var d = J.D(r.Value);
        switch (r.Kind) {
            case "key": case "action": case "click":
                work.Add(() => PressSimple(r.Value, src)); break;
            case "text": { string tx = J.S(J.Get(d, "text")) ?? ""; work.Add(() => Out.Type(tx)); break; }
            case "disable": break;
            case "toggle": {
                string combo = J.S(J.Get(d, "key")); if (string.IsNullOrEmpty(combo)) break;
                string id = src + "|" + combo;
                bool on; lock (gate) { on = toggled.Contains(id); if (on) toggled.Remove(id); else toggled.Add(id); }
                work.Add(() => { if (on) Out.ComboUp(combo); else Out.ComboDown(combo); });
                break;
            }
            case "nextprofile": if (NextProfileRequested != null) NextProfileRequested(); break;
            case "script": {
                string cmd = J.S(J.Get(d, "command")); if (string.IsNullOrEmpty(cmd)) break;
                work.Add(() => {
                    var psi = new ProcessStartInfo("cmd.exe", "/c " + cmd) { UseShellExecute = false, CreateNoWindow = true };
                    Process.Start(psi);
                });
                break;
            }
            case "macro": {
                var steps = (J.L(J.Get(d, "steps")) ?? new List<object>()).Select(x => J.S(x)).Where(x => x != null).ToList();
                var delays = J.L(J.Get(d, "delays"));
                long delay = J.N(J.Get(d, "delay"), 0);
                int press = (int)Math.Max(8, Math.Min(5000, J.N(J.Get(d, "hold"), 0))), gap = (int)Math.Max(10, Math.Min(5000, J.N(J.Get(d, "gap"), 0)));
                Action<Running> round = run => {
                    for (int j = 0; j < steps.Count && !run.Stop; j++) {
                        if (j > 0) Nap(run, delays != null && j - 1 < delays.Count ? J.N(delays[j - 1], delay) : delay);
                        if (run.Stop) return;
                        Out.ComboDown(steps[j]);
                        try { Nap(run, press); } finally { Out.ComboUp(steps[j]); }
                    }
                };
                if (steps.Count == 0) break;
                if (!J.B(J.Get(d, "repeat"), false)) { var once = new Running(); work.Add(() => round(once)); break; }
                string key = src + "|" + Json.Write(r.Value);
                var loop = new Running();
                lock (gate) {
                    Running old;
                    if (loops.TryGetValue(key, out old)) { old.Stop = true; loops.Remove(key); break; }
                    loops[key] = loop;
                }
                new Thread(() => {
                    timeBeginPeriod(1);   // exact pauses, only while the macro runs
                    try { while (!loop.Stop) { round(loop); Nap(loop, gap); } } finally { timeEndPeriod(1); }
                }) { IsBackground = true, Name = "macro" }.Start();
                break;
            }
            case "turbo": {
                string combo = J.S(J.Get(d, "key")); if (string.IsNullOrEmpty(combo)) break;
                int rate = (int)Math.Max(1, Math.Min(30, J.N(J.Get(d, "rate"), 10)));
                var t = new Thread(() => {
                    var sw = Stopwatch.StartNew(); long n = 0;
                    while (!r.Stop) {
                        Out.ComboDown(combo); Thread.Sleep(Math.Min(15, 400 / rate)); Out.ComboUp(combo);
                        n++;
                        long wait = n * 1000 / rate - sw.ElapsedMilliseconds;
                        while (wait > 0 && !r.Stop) { Thread.Sleep((int)Math.Min(wait, 10)); wait = n * 1000 / rate - sw.ElapsedMilliseconds; }
                    }
                }) { IsBackground = true };
                t.Start();
                break;
            }
            case "taphold": {
                int ms = (int)Math.Max(50, J.N(J.Get(d, "ms"), 300));
                var hold = J.Get(d, "hold");
                var t = new Thread(() => {
                    var sw = Stopwatch.StartNew();
                    while (!r.Stop && sw.ElapsedMilliseconds < ms) Thread.Sleep(5);
                    lock (r) {
                        if (r.Stop) return;
                        r.HoldFired = true;
                    }
                    work.Add(() => PressSimple(hold, src));
                }) { IsBackground = true };
                t.Start();
                break;
            }
        }
    }

    static void Release(string src, Running r) {
        var d = J.D(r.Value);
        switch (r.Kind) {
            case "shift": lock (gate) shiftHeld = false; break;
            case "key": case "action": case "click":
                work.Add(() => ReleaseSimple(r.Value, src)); break;
            case "turbo": r.Stop = true; break;
            case "taphold": {
                bool fired;
                lock (r) { r.Stop = true; fired = r.HoldFired; }
                var hold = J.Get(d, "hold"); var tap = J.Get(d, "tap");
                if (fired) work.Add(() => ReleaseSimple(hold, src));
                else work.Add(() => { PressSimple(tap, src); Thread.Sleep(10); ReleaseSimple(tap, src); });
                break;
            }
        }
    }

    // let go of everything (profile switch, emergency stop, exit)
    public static void ReleaseAll() {
        List<KeyValuePair<string, Running>> hs; List<string> tg;
        lock (gate) { hs = held.ToList(); held.Clear(); tg = toggled.ToList(); toggled.Clear(); shiftHeld = false;
            foreach (var l in loops.Values) l.Stop = true; loops.Clear(); }
        foreach (var kv in hs) {
            var r = kv.Value; r.Stop = true;
            if (r.Kind == "taphold") {
                bool fired; lock (r) fired = r.HoldFired;
                if (fired) { var hold = J.Get(J.D(r.Value), "hold"); string src = kv.Key; work.Add(() => ReleaseSimple(hold, src)); }
            } else if (r.Kind != "turbo") Release(kv.Key, r);
        }
        foreach (var id in tg) { string combo = id.Substring(id.IndexOf('|') + 1); work.Add(() => Out.ComboUp(combo)); }
    }

}
