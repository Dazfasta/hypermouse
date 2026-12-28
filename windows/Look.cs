// Look.cs – the look of Windows 11, drawn by the app itself: the window takes its colours from your wallpaper, with a soft light behind the menu.
// Works the same on Windows 10 and 11, because the app paints it itself. Nothing runs while nothing changes.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Windows.Forms;

static class Look
{
    [DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int attr, ref int val, int size);

    public static bool Wanted = true;
    /// <summary>The picture's colours: hue and strength of all of it, and of the part that catches the eye.</summary>
    static double h, s, ah, asat; static bool have;
    static Bitmap tiny;                                 // 16x10 of the picture: this is all that is kept of it
    static readonly object gate = new object();

    public static void Hsl(Color c, out double H, out double S, out double L) { H = c.GetHue(); S = c.GetSaturation(); L = c.GetBrightness(); }
    public static Color Hsl(double H, double S, double L)
    {
        H = ((H % 360) + 360) % 360 / 60; S = Math.Max(0, Math.Min(1, S)); L = Math.Max(0, Math.Min(1, L));
        double c = (1 - Math.Abs(2 * L - 1)) * S, x = c * (1 - Math.Abs(H % 2 - 1)), m = L - c / 2, r = 0, g = 0, b = 0;
        if (H < 1) { r = c; g = x; } else if (H < 2) { r = x; g = c; } else if (H < 3) { g = c; b = x; } else if (H < 4) { g = x; b = c; } else if (H < 5) { r = x; b = c; } else { r = c; b = x; }
        return Color.FromArgb((int)Math.Round((r + m) * 255), (int)Math.Round((g + m) * 255), (int)Math.Round((b + m) * 255));
    }
    public static Color Mix(Color a, Color b, double t) { return Color.FromArgb((int)(a.R + (b.R - a.R) * t), (int)(a.G + (b.G - a.G) * t), (int)(a.B + (b.B - a.B) * t)); }

    /// <summary>Looks at a picture (a small one is enough). True when the colours are clearly others than before.</summary>
    public static bool Take(Image pic)
    {
        if (pic == null) return false;
        double x = 0, y = 0, sum = 0, sat = 0; var bins = new double[36]; var bx = new double[36]; var by = new double[36]; var bs = new double[36];
        var t = new Bitmap(16, 10, PixelFormat.Format32bppPArgb);
        using (var g = Graphics.FromImage(t)) { g.InterpolationMode = InterpolationMode.HighQualityBilinear; g.PixelOffsetMode = PixelOffsetMode.Half; g.DrawImage(pic, new Rectangle(0, 0, 16, 10)); }
        using (var m = new Bitmap(48, 27, PixelFormat.Format32bppPArgb))
        {
            using (var g = Graphics.FromImage(m)) { g.InterpolationMode = InterpolationMode.HighQualityBilinear; g.PixelOffsetMode = PixelOffsetMode.Half; g.DrawImage(pic, new Rectangle(0, 0, 48, 27)); }
            for (int j = 0; j < m.Height; j++) for (int i = 0; i < m.Width; i++)
            {
                var c = m.GetPixel(i, j); double H, S, L; Hsl(c, out H, out S, out L);
                double chroma = (Math.Max(c.R, Math.Max(c.G, c.B)) - Math.Min(c.R, Math.Min(c.G, c.B))) / 255.0, a = H * Math.PI / 180;
                x += Math.Cos(a) * chroma; y += Math.Sin(a) * chroma; sat += chroma; sum++;
                int k = (int)(H / 10) % 36; double w = chroma * chroma * (0.25 + L);          // bright and clear counts most
                bins[k] += w; bx[k] += Math.Cos(a) * w; by[k] += Math.Sin(a) * w; bs[k] += chroma * w;
            }
        }
        int best = 0; double most = -1;
        for (int k = 0; k < 36; k++) { double w = bins[(k + 35) % 36] * 0.6 + bins[k] + bins[(k + 1) % 36] * 0.6; if (w > most) { most = w; best = k; } }
        double nh = Math.Atan2(y, x) * 180 / Math.PI, ns = sat / Math.Max(1, sum), X = 0, Y = 0, W = 0, Z = 0;
        for (int d = 35; d <= 37; d++) { int k = (best + d) % 36; X += bx[k]; Y += by[k]; W += bins[k]; Z += bs[k]; }
        double nah = W > 0 ? Math.Atan2(Y, X) * 180 / Math.PI : nh, nas = W > 0 ? Z / W : 0;
        lock (gate) { if (tiny != null) tiny.Dispose(); tiny = t; }
        bool other = !have || Far(nh, h) * Math.Min(ns, s) > 1.2 || Math.Abs(ns - s) > 0.05 || Far(nah, ah) > 7 || Math.Abs(nas - asat) > 0.12;
        if (other) { h = nh; s = ns; ah = nah; asat = nas; }
        have = true; Version++;
        return other;
    }
    static double Far(double a, double b) { double d = Math.Abs(a - b) % 360; return d > 180 ? 360 - d : d; }
    public static void Forget() { have = false; lock (gate) { if (tiny != null) tiny.Dispose(); tiny = null; } Version++; }
    public static bool On { get { return Wanted && have; } }
    public static int Version;

    /// <summary>Orange and yellow turn brown when they get dark, so of those there is only a hint.</summary>
    static bool Warm { get { return h > -25 && h < 75 || h > 335; } }
    /// <summary>A grey with a breath of the picture's colour, just as light as before.</summary>
    public static Color Tone(Color grey, bool dark) { return !On ? grey : Hsl(h, dark ? Math.Min(Warm ? 0.10 : 0.26, s * 0.95) : Math.Min(0.42, s * 1.5), grey.GetBrightness()); }
    public static Color Accent(Color usual, bool dark)
    {
        if (!On || asat < 0.06) return usual;
        double sat = Math.Min(1, 0.45 + asat * 0.8);
        // yellow and green look lighter than blue: the text on the button has to be readable on all of them
        double lift = dark ? 0.74 : 0.34; if (!dark && ah > 40 && ah < 200) lift = 0.27; if (dark && (ah > 215 && ah < 290)) lift = 0.78;
        return Hsl(ah, dark ? sat : sat * 0.85, lift);
    }

    // ---------- the light behind the menu ----------
    static Bitmap sheet; static int sheetVersion = -1; static Size sheetFor; static Color sheetBg;
    /// <summary>The colour at the very top: the title bar gets the same one, so it looks like one piece.</summary>
    public static Color Top;

    static void Make(Size z, Color bg, bool dark)
    {
        if (sheet != null && sheetVersion == Version && sheetFor == z && sheetBg == bg) return;
        if (sheet != null) sheet.Dispose();
        int w = Math.Max(1, z.Width / 6), hh = Math.Max(1, z.Height / 6);
        sheet = new Bitmap(w, hh, PixelFormat.Format32bppPArgb); sheetVersion = Version; sheetFor = z; sheetBg = bg;
        using (var g = Graphics.FromImage(sheet))
        {
            g.Clear(bg);
            lock (gate) if (On && tiny != null)
            {
                g.InterpolationMode = InterpolationMode.HighQualityBicubic; g.PixelOffsetMode = PixelOffsetMode.Half;
                using (var ia = new ImageAttributes()) { ia.SetWrapMode(WrapMode.TileFlipXY); g.DrawImage(tiny, new Rectangle(-w / 8, -hh / 8, w * 5 / 4, hh * 5 / 4), 0, 0, tiny.Width, tiny.Height, GraphicsUnit.Pixel, ia); }
                using (var b = new SolidBrush(Color.FromArgb(dark ? 186 : 180, bg))) g.FillRectangle(b, 0, 0, w, hh);
            }
            Top = bg;
            if (On)
            {
                long r = 0, gr = 0, bl = 0; for (int i = 0; i < w; i++) { var c = sheet.GetPixel(i, 0); r += c.R; gr += c.G; bl += c.B; }
                Top = Color.FromArgb((int)(r / w), (int)(gr / w), (int)(bl / w));
                int fade = Math.Max(2, Math.Min(hh, 26));
                using (var b = new LinearGradientBrush(new Rectangle(0, -1, w, fade + 1), Top, Color.FromArgb(0, Top), 90f)) g.FillRectangle(b, 0, 0, w, fade);
            }
        }
    }

    /// <summary>Paints the part of the light that lies behind this control.</summary>
    public static void Behind(Graphics g, Control c, Color bg, bool dark)
    {
        var f = c.FindForm(); while (f != null && !f.TopLevel && f.ParentForm != null) f = f.ParentForm;
        if (f == null || f.ClientSize.Width < 1) { g.Clear(bg); return; }
        Make(f.ClientSize, bg, dark);
        var at = c == f ? Point.Empty : f.PointToClient(c.PointToScreen(Point.Empty));
        var old = g.InterpolationMode; var po = g.PixelOffsetMode; g.InterpolationMode = InterpolationMode.HighQualityBilinear; g.PixelOffsetMode = PixelOffsetMode.Half;
        using (var ia = new ImageAttributes()) { ia.SetWrapMode(WrapMode.TileFlipXY); g.DrawImage(sheet, new Rectangle(-at.X, -at.Y, f.ClientSize.Width, f.ClientSize.Height), 0, 0, sheet.Width, sheet.Height, GraphicsUnit.Pixel, ia); }
        g.InterpolationMode = old; g.PixelOffsetMode = po;
    }

    /// <summary>The title bar in the same colour (Windows 11; Windows 10 keeps its own).</summary>
    public static void Caption(Form f, Color bg, bool dark, bool light = true)
    {
        if (!f.IsHandleCreated || f.ClientSize.Width < 1) return;
        try { if (light) Make(f.ClientSize, bg, dark); var Top = light ? Look.Top : bg; int v = Top.R | Top.G << 8 | Top.B << 16; DwmSetWindowAttribute(f.Handle, 35, ref v, 4); } catch { }
    }
    public static void Drop() { if (sheet != null) sheet.Dispose(); sheet = null; }
}

/// <summary>A tiny copy of the wallpaper you have now, from Windows' own store of small pictures: the big file is never opened here.</summary>
static class Wallpaper {
    [ComImport, Guid("bcc18b79-ba16-442f-80c4-8a59c30c463b"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IShellItemImageFactory { [PreserveSig] int GetImage(Size size, int flags, out IntPtr bmp); }
    [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = false)] static extern void SHCreateItemFromParsingName(string path, IntPtr ctx, [In] ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out IShellItemImageFactory item);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int SystemParametersInfo(int a, int len, System.Text.StringBuilder s, int f);
    [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr h);
    static string file; static DateTime when;
    /// <summary>Null when there is none, or when it is still the same one.</summary>
    public static Image Fresh() {
        try {
            var s = new System.Text.StringBuilder(520); SystemParametersInfo(0x73, s.Capacity, s, 0); string p = s.ToString();
            string own = System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), @"Microsoft\Windows\Themes\TranscodedWallpaper");
            if (p == "" || !System.IO.File.Exists(p)) p = own; if (!System.IO.File.Exists(p)) { file = null; return null; }
            var t = System.IO.File.GetLastWriteTimeUtc(p); if (p == file && t == when) return null;
            Image im = null;
            if (System.IO.Path.HasExtension(p)) {
                var iid = typeof(IShellItemImageFactory).GUID; IShellItemImageFactory f; IntPtr h; SHCreateItemFromParsingName(p, IntPtr.Zero, ref iid, out f);
                if (f.GetImage(new Size(96, 96), 0x8 | 0x1, out h) == 0) { im = Image.FromHbitmap(h); DeleteObject(h); }        // only the picture, never the icon of a file type
                Marshal.ReleaseComObject(f);
            }
            if (im == null) using (var ms = new System.IO.MemoryStream(System.IO.File.ReadAllBytes(p))) using (var big = Image.FromStream(ms, false, false)) im = new Bitmap(big, 96, 54);
            file = p; when = t; return im;
        } catch (Exception) { return null; }
    }
}

/// <summary>Sizes are written for a screen at 100 %. At 125, 150 or 200 % everything grows by the same amount.</summary>
static class Px {
    public static readonly float S = Scale();
    static float Scale() { try { using (var g = Graphics.FromHwnd(IntPtr.Zero)) return Math.Max(1f, g.DpiX / 96f); } catch (Exception) { return 1f; } }
    public static int P(double v) { return (int)Math.Round(v * S); }
    public static float F(double v) { return (float)(v * S); }
    /// <summary>A window size that never gets bigger than the screen.</summary>
    public static Size Fit(int w, int h) { var a = Screen.PrimaryScreen.WorkingArea; return new Size(Math.Min(P(w), a.Width - 16), Math.Min(P(h), a.Height - 16)); }
}

/// <summary>Drawing in the Windows 11 way.</summary>
static class Fl {
    static string icons;
    public static Font Icons(float size) { if (icons == null) { icons = "Segoe MDL2 Assets"; try { using (new FontFamily("Segoe Fluent Icons")) icons = "Segoe Fluent Icons"; } catch (Exception) { } } return new Font(icons, size); }
    public static GraphicsPath Round(RectangleF r, float rad) {
        var p = new GraphicsPath(); float d = Math.Min(Px.F(rad) * 2, Math.Min(r.Width, r.Height)); if (d <= 0) { p.AddRectangle(r); return p; }
        p.AddArc(r.Left, r.Top, d, d, 180, 90); p.AddArc(r.Right - d, r.Top, d, d, 270, 90); p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.Left, r.Bottom - d, d, d, 90, 90); p.CloseFigure(); return p;
    }
    public static void Fill(Graphics g, RectangleF r, float rad, Color fill, Color stroke) {
        using (var p = Round(r, rad)) { if (fill.A > 0) using (var b = new SolidBrush(fill)) g.FillPath(b, p); if (stroke.A > 0) using (var pen = new Pen(stroke, Px.F(1))) g.DrawPath(pen, p); }
    }
    public static Color Under(Control c) { var p = c.Parent; while (p != null && p.BackColor.A < 255) p = p.Parent; return p != null ? p.BackColor : Th.Bg; }
}

/// <summary>A button in the Windows 11 way. Its colour is BackColor, as on any other button; Glyph is a symbol instead of words.</summary>
class Btn : Button {
    bool hover, down; public string Glyph; public bool Accent;
    public Btn() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw, true); }
    protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); base.OnMouseEnter(e); }
    protected override void OnMouseLeave(EventArgs e) { hover = down = false; Invalidate(); base.OnMouseLeave(e); }
    protected override void OnMouseDown(MouseEventArgs e) { down = true; Invalidate(); base.OnMouseDown(e); }
    protected override void OnMouseUp(MouseEventArgs e) { down = false; Invalidate(); base.OnMouseUp(e); }
    protected override void OnPaint(PaintEventArgs e) {
        var g = e.Graphics; g.Clear(Fl.Under(this)); g.SmoothingMode = SmoothingMode.AntiAlias; var ink = Th.Dark ? Color.White : Color.Black;
        var fill = BackColor; if (!Enabled) fill = Look.Mix(fill, Fl.Under(this), 0.5); else if (Accent) fill = Look.Mix(fill, Fl.Under(this), down ? 0.2 : hover ? 0.1 : 0); else if (hover) fill = Look.Mix(fill, ink, down ? 0.02 : 0.07);
        var r = new RectangleF(Px.F(0.5), Px.F(0.5), Width - Px.F(1.5), Height - Px.F(1.5)); Fl.Fill(g, r, 4, fill, Accent ? Color.Empty : Th.Edge);
        if (Focused && ShowFocusCues) using (var pen = new Pen(Th.Fg, Px.F(2))) using (var p = Fl.Round(new RectangleF(Px.F(1), Px.F(1), Width - Px.F(3), Height - Px.F(3)), 5)) g.DrawPath(pen, p);
        var fl = TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPadding | TextFormatFlags.NoPrefix | TextFormatFlags.SingleLine | TextFormatFlags.EndEllipsis; var fg = Enabled ? (down && !Accent ? Look.Mix(ForeColor, fill, 0.3) : ForeColor) : Th.Dim;
        if (Glyph != null) using (var f = Fl.Icons(11f)) TextRenderer.DrawText(g, Glyph, f, new Rectangle(0, 0, Width, Height), fg, fl); else TextRenderer.DrawText(g, Text, Font, new Rectangle(Px.P(6), 0, Width - Px.P(12), Height), fg, fl);
    }
}

/// <summary>A list to choose from, closed it looks like a button with an arrow.</summary>
class Drop : ComboBox {
    bool hover;
    public Drop() { SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true); DropDownStyle = ComboBoxStyle.DropDownList; DrawMode = DrawMode.OwnerDrawFixed; FlatStyle = FlatStyle.Flat; Cursor = Cursors.Hand; ItemHeight = Px.P(26); }
    protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); base.OnMouseEnter(e); }
    protected override void OnMouseLeave(EventArgs e) { hover = false; Invalidate(); base.OnMouseLeave(e); }
    protected override void OnSelectedIndexChanged(EventArgs e) { Invalidate(); base.OnSelectedIndexChanged(e); }
    protected override void OnGotFocus(EventArgs e) { Invalidate(); base.OnGotFocus(e); }
    protected override void OnLostFocus(EventArgs e) { Invalidate(); base.OnLostFocus(e); }
    protected override void OnPaint(PaintEventArgs e) {
        var g = e.Graphics; g.Clear(Fl.Under(this)); g.SmoothingMode = SmoothingMode.AntiAlias; Fl.Fill(g, new RectangleF(Px.F(0.5), Px.F(0.5), Width - Px.F(1.5), Height - Px.F(1.5)), 4, hover ? Look.Mix(Th.Btn, Th.Dark ? Color.White : Color.Black, 0.05) : Th.Btn, Th.Edge);
        if (Focused && ShowFocusCues) using (var pen = new Pen(Th.Fg, Px.F(2))) using (var p = Fl.Round(new RectangleF(Px.F(1), Px.F(1), Width - Px.F(3), Height - Px.F(3)), 5)) g.DrawPath(pen, p);
        var fl = TextFormatFlags.VerticalCenter | TextFormatFlags.NoPadding | TextFormatFlags.NoPrefix | TextFormatFlags.SingleLine | TextFormatFlags.EndEllipsis;
        if (SelectedIndex >= 0) TextRenderer.DrawText(g, GetItemText(Items[SelectedIndex]), Font, new Rectangle(Px.P(11), 0, Width - Px.P(40), Height), Enabled ? Th.Fg : Th.Dim, fl); using (var f = Fl.Icons(8f)) TextRenderer.DrawText(g, "\uE70D", f, new Rectangle(Width - Px.P(28), Px.P(1), Px.P(18), Height), Th.Dim, fl | TextFormatFlags.HorizontalCenter);
    }
    protected override void OnDrawItem(DrawItemEventArgs e) {
        if (e.Index < 0) return; var g = e.Graphics; bool on = (e.State & DrawItemState.Selected) != 0; using (var b = new SolidBrush(Th.Menu)) g.FillRectangle(b, e.Bounds); g.SmoothingMode = SmoothingMode.AntiAlias; var r = new RectangleF(e.Bounds.X + Px.F(3), e.Bounds.Y + Px.F(1), e.Bounds.Width - Px.F(7), e.Bounds.Height - Px.F(3));
        if (on) Fl.Fill(g, r, 4, Th.BtnHover, Color.Empty); if (e.Index == SelectedIndex) Fl.Fill(g, new RectangleF(r.X, r.Y + r.Height / 2 - Px.F(7), Px.F(3), Px.F(14)), 1.5f, Th.Accent, Color.Empty);
        TextRenderer.DrawText(g, GetItemText(Items[e.Index]), Font, new Rectangle(e.Bounds.X + Px.P(13), e.Bounds.Y, e.Bounds.Width - Px.P(18), e.Bounds.Height), Th.Fg, TextFormatFlags.VerticalCenter | TextFormatFlags.NoPadding | TextFormatFlags.NoPrefix | TextFormatFlags.SingleLine | TextFormatFlags.EndEllipsis);
    }
}

/// <summary>One line in the menu to the left.</summary>
class NavItem : Control {
    bool on, hover, down; public string Glyph = ""; public Color Tint = Color.Empty;
    public bool On { get { return on; } set { on = value; Invalidate(); } }
    public NavItem() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw | ControlStyles.Selectable | ControlStyles.StandardClick, true); Height = Px.P(38); Cursor = Cursors.Hand; }
    protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); base.OnMouseEnter(e); }
    protected override void OnMouseLeave(EventArgs e) { hover = down = false; Invalidate(); base.OnMouseLeave(e); }
    protected override void OnMouseDown(MouseEventArgs e) { down = true; Invalidate(); base.OnMouseDown(e); }
    protected override void OnMouseUp(MouseEventArgs e) { down = false; Invalidate(); base.OnMouseUp(e); }
    protected override void OnGotFocus(EventArgs e) { Invalidate(); base.OnGotFocus(e); }
    protected override void OnLostFocus(EventArgs e) { Invalidate(); base.OnLostFocus(e); }
    protected override void OnKeyUp(KeyEventArgs e) { if (e.KeyCode == Keys.Space || e.KeyCode == Keys.Enter) OnClick(EventArgs.Empty); base.OnKeyUp(e); }
    protected override void OnPaint(PaintEventArgs e) {
        var g = e.Graphics; Look.Behind(g, this, Th.Side, Th.Dark); g.SmoothingMode = SmoothingMode.AntiAlias; int a = (on ? 20 : 0) + (hover ? (down ? 8 : 14) : 0);
        if (a > 0) Fl.Fill(g, new RectangleF(0, 0, Width - Px.F(1), Height - Px.F(1)), 5, Color.FromArgb(a, Th.Dark ? Color.White : Color.Black), Color.Empty); if (on) Fl.Fill(g, new RectangleF(0, Height / 2f - Px.F(8.5), Px.F(3), Px.F(16)), 1.5f, Th.Accent, Color.Empty);
        if (Focused && ShowFocusCues) using (var pen = new Pen(Th.Fg, Px.F(2))) using (var p = Fl.Round(new RectangleF(Px.F(1), Px.F(1), Width - Px.F(3), Height - Px.F(3)), 5)) g.DrawPath(pen, p);
        var fl = TextFormatFlags.NoPadding | TextFormatFlags.VerticalCenter | TextFormatFlags.SingleLine | TextFormatFlags.EndEllipsis | TextFormatFlags.NoPrefix;
        using (var f = Fl.Icons(12f)) TextRenderer.DrawText(g, Glyph, f, new Rectangle(Px.P(11), 0, Px.P(20), Height), Tint != Color.Empty ? Tint : Th.Fg, fl | TextFormatFlags.HorizontalCenter); TextRenderer.DrawText(g, Text, Font, new Rectangle(Px.P(44), 0, Width - Px.P(50), Height), Th.Fg, fl);
    }
}

/// <summary>The menu's own ground: the soft light of the wallpaper.</summary>
class SidePanel : Panel {
    public SidePanel() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw, true); }
    protected override void OnPaintBackground(PaintEventArgs e) { Look.Behind(e.Graphics, this, Th.Side, Th.Dark); }
}
/// <summary>Stays where you scrolled to when you come back from another program; only the Tab key moves it to the next button.</summary>
class Pages : Panel {
    [DllImport("user32.dll")] static extern short GetKeyState(int key);
    protected override Point ScrollToControl(Control c) { return GetKeyState(9) < 0 ? base.ScrollToControl(c) : DisplayRectangle.Location; }
}
/// <summary>What lies to the right of the menu: a sheet with a rounded corner.</summary>
class Sheet : Panel {
    public Sheet() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw, true); }
    protected override void OnPaintBackground(PaintEventArgs e) {
        var g = e.Graphics; Look.Behind(g, this, Th.Side, Th.Dark); g.SmoothingMode = SmoothingMode.AntiAlias; Fl.Fill(g, new RectangleF(Px.F(0.5), Px.F(0.5), Width + Px.F(20), Height + Px.F(20)), 9, Th.Bg, Th.Edge);
    }
}
