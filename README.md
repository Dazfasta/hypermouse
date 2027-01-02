<div align="center">

<img src="docs/logo.svg" width="112" alt="Hypermouse logo">

# Hypermouse

**Give every mouse button a new job – per game, per program – on Linux, Windows and macOS.**

Keys, shortcuts, macros, turbo, tap/hold, hypershift, DPI and scripts in one clean app.
Works with any mouse, from a 5-button office mouse to a 12-button MMO mouse.

<a href="docs/demo.mp4"><img src="docs/demo.webp" alt="Hypermouse: press a mouse button and its row lights up, a macro that repeats a click, a profile for each program"></a>

<p align="center">
<a href="https://github.com/Dazfasta/hypermouse/releases/latest/download/Hypermouse-Windows.zip"><img src="docs/get-windows.png" width="230" alt="Download for Windows 10 and 11"></a>
<a href="https://github.com/Dazfasta/hypermouse/releases/latest/download/Hypermouse-macOS.zip"><img src="docs/get-mac.png" width="230" alt="Download for macOS 13 or newer"></a>
<a href="https://github.com/Dazfasta/hypermouse/releases/latest"><img src="docs/get-linux.png" width="230" alt="Download for Linux: .deb, .rpm and Arch"></a>
</p>

[How to install it](#install)

[![License: GPL v3](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
![Linux](https://img.shields.io/badge/Linux-informational?logo=linux&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-informational?logo=windows&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-informational?logo=apple&logoColor=white)
![GTK 4](https://img.shields.io/badge/GTK-4%20%2B%20libadwaita-4a86cf)
![Wayland](https://img.shields.io/badge/Wayland-%26%20X11-success)

<a href="https://ko-fi.com/dazfasta"><img src="https://img.shields.io/badge/Donate-%E2%9D%A4-db61a2?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>


</div>

---

## Why Hypermouse?

Gaming mice come with heavy vendor software – or none at all if it's a budget mouse. On Linux and macOS you usually get nothing.
Hypermouse gives you the features of Razer Synapse, Logitech G Hub and X-Mouse Button Control –
**for any mouse, in one simple window**.

| | Hypermouse | No app / editing configs by hand |
|---|:---:|:---:|
| Bindings switch automatically per program | ✅ | ⚙️ |
| Learns your mouse – press a button and it shows up | ✅ | ❌ |
| Macros with your own timing, turbo, tap/hold | ✅ | ⚙️ |
| Hypershift (a second layer for every button) | ✅ | ⚙️ |
| DPI per game (Razer, Logitech and more – Linux) | ✅ | ❌ |
| RGB per program or for the whole computer (Linux) | ✅ | ❌ |
| Mouse battery and plugged in / unplugged (Linux) | ✅ | ❌ |
| Emergency stop, tray icon, backups | ✅ | ❌ |

## Features

Simple by default – everything extra lives behind **Settings → Advanced features**.

**Everyone**
- 🎮 **Profiles per program** – bindings follow the focused window. Or make a profile for *all programs*.
- 🖱️ **Learns your mouse** – press a button and its row appears; only real mice are listed.
- 🎯 **Pick window** – click *Pick window…*, switch to the game, done.
- ⚡ **Common actions** – copy, paste, back/forward, tabs, play/pause, volume, screenshot …
- ⌨️ **Any key or shortcut**, **mouse clicks** (incl. double click), or **disable** a button.
- 🛑 **Emergency stop** – one shortcut turns everything off and on (`Ctrl+Alt+End` on GNOME).
- 🔔 **Tray icon** and a short notice when a profile becomes active.
- 🌍 **9 languages**, light and dark theme.

**Advanced**
- ⏱️ **Tap / hold** – a quick press does one thing, holding does another.
- 🔒 **Hold down** – press once to keep a key held (auto-walk), press again to let go.
- 📼 **Macros** – keys in order, with a fixed pause or **your own recorded timing**.
- 🔁 **Turbo** – hold the button and the key repeats, 1–30 times per second.
- 🧬 **Hypershift** – hold one button and every other button gets a second binding.
- 🔀 **Switch profile** with a mouse button.
- 🎚️ **DPI per profile** – back to normal when you leave the game (OpenRazer / libratbag).
- 🎨 **Lighting** – one colour everywhere or a colour per program; static, breathing, rainbow, wave
  and ready-made colours. Your own lighting comes back when you turn it off (Linux, off by default).
- 🔋 **Battery** – each wireless mouse's battery and whether it's plugged in, right in the title bar (Linux).
- 📝 **Type text** and **run commands or scripts**.
- 💾 **Export / import** profiles to share them, plus **automatic backups**.

## Screenshots

| Tap / hold on one button | Profiles per program, hypershift and DPI | Settings |
|:---:|:---:|:---:|
| <img src="docs/screenshots/2-tap-hold-dialog.png" width="300"> | <img src="docs/screenshots/3-programs.png" width="300"> | <img src="docs/screenshots/4-settings.png" width="300"> |

**On Windows**, in the style of Windows 11 and in the colours of your wallpaper:

<a href="docs/windows.mp4"><img src="docs/windows.webp" alt="Hypermouse on Windows: press a button and its row lights up, make a macro, and give every program a profile of its own"></a>

| Press a button and its row lights up | Macros with your own timing | A profile for every program |
|:---:|:---:|:---:|
| <img src="docs/screenshots/windows-buttons.jpg" width="300"> | <img src="docs/screenshots/windows-macro.jpg" width="300"> | <img src="docs/screenshots/windows-programs.jpg" width="300"> |

## Install

### Windows 10 / 11

1. Download **[Hypermouse-Windows.zip](https://github.com/Dazfasta/hypermouse/releases/latest/download/Hypermouse-Windows.zip)** and unzip it anywhere.
2. Run **Hypermouse.exe**. No installer and no admin rights needed – it lives in the tray.

**Portable:** put an empty file named `portable.txt` next to Hypermouse.exe and start it again. Profiles and settings are then saved in that folder instead of `%APPDATA%`.

Windows SmartScreen may warn because the app is new and unsigned: click **More info → Run anyway**.
Mice whose side buttons send *keyboard keys* (many MMO and budget mice) need the free
Interception driver – Hypermouse tells you on the first page and installs it with one click.

### macOS 13 or newer (Apple silicon and Intel)

1. Download **[Hypermouse-macOS.zip](https://github.com/Dazfasta/hypermouse/releases/latest/download/Hypermouse-macOS.zip)**, unzip it and move **Hypermouse** to **Applications**.
2. The app is not notarized yet: the first time, **right-click → Open → Open**
   (or System Settings → Privacy & Security → **Open Anyway**).
3. Allow Hypermouse under **System Settings → Privacy & Security → Accessibility**,
   and under **Input Monitoring** if your mouse sends keys. The app shows you where.
   On macOS 27 the first list is called **System & App Protection Override**.

Does it not work after an update, although the switch is on? macOS remembers the old version. Take Hypermouse away from both lists with **−**, and open the app again.

It lives in the menu bar. Build it yourself with `mac/build.sh` (needs only `xcode-select --install`).

### Linux

**Ubuntu, Linux Mint, Pop!_OS, Debian 13, Fedora, openSUSE** – download, double-click, install:

| Your Linux | Download |
|---|---|
| Ubuntu 24.04+, Linux Mint 22+, Pop!_OS, Debian 13+ | [**hypermouse_amd64.deb**](https://github.com/Dazfasta/hypermouse/releases/latest) |
| Fedora 40+, openSUSE Tumbleweed | [**hypermouse.x86_64.rpm**](https://github.com/Dazfasta/hypermouse/releases/latest) |

Open the file you downloaded – it opens in your software center – and press **Install**.
Then open **Hypermouse** from your app menu. Everything it needs comes with it (also [xremap](https://github.com/xremap/xremap)).
If something is missing – like the GNOME extension or access to an MMO side keypad – a bar at the top of the window
says so, with a button that fixes it.

**Arch, Manjaro, EndeavourOS, CachyOS and every other distribution** – one line installs everything:

1. Open the **Terminal** (press **Ctrl + Alt + T**, or search for "Terminal" in your app menu).
2. Copy this line, paste it into the terminal (**Ctrl + Shift + V**) and press **Enter**:

   ```sh
   curl -fsSL https://raw.githubusercontent.com/Dazfasta/hypermouse/main/install.sh | bash
   ```

3. Type your password when it asks (nothing shows while you type – that's normal) and press **Enter**.
4. When it says it's done, **log out and in again**, then open **Hypermouse** from your app menu.

The installer uses your package manager (apt, dnf, zypper or pacman) for the dependencies,
installs [xremap](https://github.com/xremap/xremap) if you don't have it (the *full* build that works on every desktop),
and on GNOME also the xremap Shell extension.

**Updates:** Hypermouse tells you when a new version is out – press **Update** in the bar at the top of the window.
It works the same whether you installed the package or used the one-line installer.

Uninstall: remove **Hypermouse** in your software center, or – after the one-line installer –
`curl -fsSL https://raw.githubusercontent.com/Dazfasta/hypermouse/main/install.sh | bash -s -- --uninstall`

### Linux – from source

```sh
git clone https://github.com/Dazfasta/hypermouse && cd hypermouse && ./install.sh
```

### Linux compatibility

Hypermouse needs **libadwaita 1.5 or newer** – Ubuntu 24.04+, Linux Mint 22+, Fedora 40+, Debian 13+,
openSUSE Tumbleweed, Arch / Manjaro / EndeavourOS / CachyOS and other up-to-date distributions.

| Desktop | Status | Window detection |
|---|---|---|
| GNOME (Wayland) | ✅ tested | xremap GNOME extension (installed for you) |
| KDE Plasma | 🧪 should work – please report | KWin itself (built in) |
| Hyprland | 🧪 should work – please report | `hyprctl` |
| Sway / wlroots | 🧪 should work – please report | `swaymsg` |
| niri | 🧪 should work – please report | `niri msg` |
| X11 (Xfce, Cinnamon, MATE …) | 🧪 should work – please report | `xprop` |

Something not working on your setup? [Open an issue](https://github.com/Dazfasta/hypermouse/issues) –
it gets fixed quickly.

> **MMO mice** (Razer Naga, Logitech G600 …): the installer adds you to the `input` group so the side keypad works.

## How it works

**Windows:** a low-level mouse hook catches the buttons and sends keys with `SendInput`. Profiles: `%APPDATA%\Hypermouse\profiles.json`.
**macOS:** a Quartz event tap (Accessibility permission) does the same. Profiles: `~/Library/Application Support/Hypermouse/profiles.json`.
The profile file format is the same everywhere, so you can export on one system and import on another.

**Linux:** your profiles live in `~/.config/hypermouse/profiles.json`. Hypermouse turns them into an xremap config
and runs xremap as a user service on **only the mice you chose** – your keyboard is never touched.
A small helper shows the tray icon, sets DPI, and makes sure turbo, held keys and hypershift stop
when you leave a program.

```sh
hypermouse --toggle        # emergency stop: all bindings off / on
hypermouse --next-profile  # switch to the next profile for the current program
```

## A note on online games

Changing which key a button sends is harmless. **Macros, turbo and hold-down** do several things per
press and can break the rules of some online games – check the game's rules first.

## Contributing

Translations, desktop support and bug reports are very welcome – see [CONTRIBUTING.md](CONTRIBUTING.md).

## Support the project

Hypermouse is free and open source. If it makes your mouse better, you can support it:

<a href="https://ko-fi.com/dazfasta"><img src="https://img.shields.io/badge/Donate-%E2%9D%A4-db61a2?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>

⭐ **Starring the repository** also helps others find it.

## Also by me

🌄 **[Dayscape](https://github.com/Dazfasta/dayscape)** – wallpapers that follow the sun and the real moon where you live. Free and open source, for Linux, Windows and Mac.

## License

[GPL-3.0-or-later](LICENSE)
