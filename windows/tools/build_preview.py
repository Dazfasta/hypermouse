"""Build the input-free WinForms preview in a separate directory (Windows)."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

WINDOWS = Path(__file__).resolve().parents[1]
OUT = WINDOWS.parents[1] / "prova-italiana"
OUT.mkdir(exist_ok=True)
changes = {
    "Core.cs": {
        'Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Hypermouse"':
            'AppDomain.CurrentDomain.BaseDirectory, "config"',
    },
    "Ui.cs": {
        '"Hypermouse-io.github.dazfasta"': '"Hypermouse-preview-io.github.dazfasta"',
        '"Hypermouse-show-io.github.dazfasta"': '"Hypermouse-preview-show-io.github.dazfasta"',
        "Intercept.Start();": "", "Engine.Start();": "", "Engine.Shutdown();": "",
        "Native.UnregisterHotKey(Handle, HotkeyId);": "",
        "Native.RegisterHotKey(Handle, HotkeyId, mods, k.Vk);": "return;",
        "l.Click += (s, e) => InstallInterception(l);": "l.Enabled = false;",
        "Switch(Autostart, on => { Autostart = on; })": "new Toggle { Enabled = false }",
        "updTimer.Start();": "",
        "updStarted = true; CheckUpdate(false);": "updStarted = true;",
        "c.Click += (s, e) => CheckUpdate(true);": "c.Enabled = false;",
        'Text = "Hypermouse"; Icon =': 'Text = "Hypermouse · Anteprima"; Icon =',
    },
}
with tempfile.TemporaryDirectory() as tmp:
    sources = []
    for name in ("Core.cs", "Engine.cs", "Ui.cs", "Strings.cs"):
        source = (WINDOWS / name).read_text(encoding="utf-8")
        for before, after in changes.get(name, {}).items():
            if before not in source:
                raise ValueError(f"Preview isolation requires review: {before}")
            source = source.replace(before, after)
        target = Path(tmp) / name
        target.write_text(source, encoding="utf-8")
        sources.append(str(target))
    csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    args = ["/nologo", "/platform:x64", "/codepage:65001", "/optimize+",
            "/win32icon:hypermouse.ico", "/win32manifest:app.manifest"]
    args += ["/r:" + lib + ".dll" for lib in ("System.Windows.Forms", "System.Drawing",
             "System.IO.Compression", "System.IO.Compression.FileSystem")]
    subprocess.run([csc, *args, "/target:winexe", "/out:" + str(OUT / "Hypermouse.exe"), *sources], cwd=WINDOWS, check=True)
    if "--test" in sys.argv:
        exe = Path(tmp) / "Verify.exe"
        subprocess.run([csc, *args, "/target:exe", "/main:Verify", "/out:" + str(exe), *sources,
                        str(WINDOWS / "tools/Verify.cs")], cwd=WINDOWS, check=True)
        subprocess.run([exe], cwd=tmp, check=True)
