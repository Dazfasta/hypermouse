# Changelog

## 1.2.12

- **Windows, portable mode:** put an empty file named `portable.txt` next to Hypermouse.exe, and profiles and settings are saved in that folder instead of AppData. The profiles you already have are copied there the first time
- **Windows, mice with many side buttons:** the first page now tells you right away that the side buttons need a free add-on, with a button that installs it. Before, you had to find it in Settings. Your mouse doesn't need it? Click Not needed and the bar is gone
- Windows: if the add-on was already on the computer, Hypermouse said "Could not install". Now it just starts using it, without a restart

## 1.2.11

- **Copy a profile:** the new button next to + makes a new profile with all the buttons you have already set. Choose its programs and change only what
  should be different (Linux, Windows, macOS)
- Linux: **mouse buttons start at login on Cinnamon (Linux Mint), XFCE, MATE and others too.** Before, they had to be switched on by hand after every login

## 1.2.10

- macOS: **Shift, Ctrl, Option or Cmd alone on a mouse button**, as on Linux and Windows. It is held down for as long as you hold the mouse button,
  so Shift + click and Cmd + click work too
- Windows: **right size on screens set to 125, 150 or 200 %.** Headings, symbols and buttons were cut off, because only the text grew. Now everything grows together, and the window never gets bigger than the screen
- Windows: the empty space at the bottom of Settings is gone
- Windows: the page stays where you scrolled to when you come back from another program

## 1.2.9

- **Shift, Ctrl, Alt or Super alone on a mouse button** (Linux, Windows): click the button next to Sends, press the key and let go.
  It is held down for as long as you hold the mouse button, so Shift + click and Ctrl + click work too. Ctrl + Shift together also works.
  macOS gets this in a later version
- Linux: a button with one job in a program and another in the "everywhere" profile, or with Hypershift, always does the right one

## 1.2.8

- Windows: a new look. Rounded cards, symbols before every button, and lists and switches in the Windows 11 style.
- Windows: the window takes its colours from your wallpaper. It can be turned off under Settings.
- Windows: **typed text comes out right in slow programs too.** "Type text" could mix up letters in the new Notepad, so that "då" became "åå". It now
  presses the real keys of your own keyboard layout
- Windows: the number boxes are dark in dark mode
- Linux: **the window opens three times as fast.** It no longer waits for every keyboard, headset and mouse on the computer to answer first

## 1.2.7

- **Mouse clicks in macros:** choose Add click and pick left, right or middle. Works together with keys
- **Repeat until I press again:** one press starts the macro, the next press stops it. You set the pause between rounds
- **Hold each press:** how long every key or click in a macro is held down
- **Turbo and Hold down can use mouse clicks too**, not only keys
- Windows: the small list button next to a key was almost invisible
- Linux: the window now grows when you choose Macro, before you had to scroll to see the settings

## 1.2.6

- **Dark mode is one simple choice:** follow the device, on or off
- Clearer Swedish texts

## 1.2.5

- **Donate is easy to find:** a button right under the tabs, on every page, on Linux, Windows and macOS

## 1.2.4

- Windows: **Razer's special buttons can get a new job too:** DPI up and down, the profile button and the sensitivity button by the thumb
  (Basilisk and others). Press one with Hypermouse open and it shows up under Buttons. Razer Synapse needs to be running. If the button
  still does its old job as well, set it to Disabled in Synapse. Hypermouse only listens, it changes nothing in the mouse

## 1.2.3

- Windows: **your mouse shows up under Settings → Mice**, with its real name, as soon as you move it. Before, only mice with a
  keypad on the side were listed
- Windows: **a keyboard is never taken for a mouse.** Some keyboards (Corsair K70 and others) tell Windows that they are also a
  mouse. Now only something that has moved the pointer counts as a mouse

## 1.2.2

- **Only mice, never a keyboard** (Windows, macOS). Some keyboards and wireless receivers also say that they are a mouse,
  and every key you typed could end up in the list as "Mouse key …". Hypermouse now finds that out by itself, and the
  keys leave the list. Buttons you have set up stay.
- Windows: ordinary keyboards are no longer listed under Mice in the settings
- Windows: mice with side buttons over Bluetooth, and mice plugged in after the start, are found too

## 1.2.1

- **Italian** in the app on Linux, Windows and macOS. Thanks to TurboTommy95!
- Windows: turning the wheel on the Buttons page no longer makes the page jump back. Also by TurboTommy95

## 1.2.0

- **Linux: save your buttons in the mouse itself (beta).** Choose **In the app** or **In the mouse** under "Where your
  buttons are saved". In the mouse they work on any computer, also without Hypermouse.
  - Razer mice with on-board memory, and the mice libratbag knows (many from Logitech, SteelSeries, ASUS, Roccat, Glorious …)
  - Plain keys, shortcuts, media keys, clicks and turbo fit in the mouse. Macros, text, programs and Hypershift stay in the
    app – Hypermouse tells you which ones.
  - Confirmed on a real Razer Naga V2 Pro. Other models are beta: tell us how it went.
  - The mouse is read and copied to your computer before anything is written, every button is checked afterwards, and
    **Put back** restores it as it was.
- **Keep this colour in the device (beta)** for Razer mice and mouse mats: no program has to set it after every start
- **Report a problem** fills in what the mouse answered, so a model that doesn't work yet can be fixed
- **Feedback inside the app** (Linux, Windows, macOS): write what is good, wrong or missing and press Send. No account needed
- **Donate:** Hypermouse is free. If you want to give something back, there is a Donate row in Settings.

## 1.1.9

- Linux (GNOME): the profile could go missing when a program opened with no other window in front – fixed

## 1.1.8

- **Linux: the tray is down from about 56 to 7 MB and sleeps until something happens.** It used to look twice a
  second which program is in front; now GNOME, KDE Plasma, Hyprland, Sway, Niri and X11 tell it when that changes.
- **KDE Plasma:** switching profiles no longer needs `kdotool`, and no longer starts a program twice a second
- Linux: the window stays open when the tray restarts
- **Windows:** no more look at the active program every second – Windows tells Hypermouse when it changes

## 1.1.7

- **Welcome guide** the first time you open Hypermouse (Linux, Windows, macOS): three short steps,
  and on Linux a live count of the buttons it has found. **Got it** hides it for good.
- **Lighter on Linux:**
  - the window uses about a third of the memory (≈ 340 → 110 MB)
  - it only listens to your mouse while the window is in front – nothing while you play
  - it no longer re-opens every input device every 3 seconds, and reads the mouse battery every 20 s
  - the tray only talks to the panel when something changed, and checks the service without starting a program
- macOS builds now come straight from GitHub, like Windows and Linux

## 1.1.6

- **Linux: download and double-click to install** – `.deb` for Ubuntu, Linux Mint, Pop!_OS and Debian 13,
  `.rpm` for Fedora and openSUSE. No terminal needed – xremap comes with it.
- Linux: when something is missing, the bar at the top now has a button that fixes it – **Allow** gives
  access to an MMO mouse's side keypad, **Install** adds the xremap GNOME extension
- Linux: the **Update** button also works when you installed the `.deb` or `.rpm`
- Windows and macOS: a pressed mouse button now lights up at once and fades out softly, like on Linux

## 1.1.5

- Linux: a pressed mouse button now lights up at once and fades out softly

## 1.1.4 (Windows and macOS)

- **Updates from the app on Windows and macOS too** – when a new version is out, a bar at the top
  (and the tray / menu bar menu) says so; one click downloads and installs it, and Hypermouse restarts
  by itself. Your profiles are kept. Checked at most every 3 hours, so it costs nothing.
- Settings shows the version and has a **Check for updates** button
- More of the app is translated on Windows and macOS
- macOS: after an update, macOS may ask you to allow Accessibility again

## 1.1.3 (Linux)

- LibreOffice profiles now work on KDE, X11 and XWayland too (LibreOffice's windows can be called
  "Soffice", "soffice.bin" … there – all of them count as LibreOffice now)
- Double-click (or middle-click) the tray icon to open Hypermouse
- Send feedback has moved to the bottom of Settings, next to the version and a **Check for updates** button
- New versions are found sooner: checked each time you open Hypermouse (at most every 3 hours)

## 1.1.2 (Linux)

- **Updates from the app** – when a new version is out, a bar at the top says so; one click downloads
  and installs it (with a progress bar) and Hypermouse restarts. Checked at most once a day.
  Installed with a package manager (AUR …)? Then the bar just tells you, and the package manager updates it.
- Profiles find the right program even when it names its windows differently – LibreOffice
  (Writer, Calc, the start window and dialogs all count as LibreOffice) and programs whose
  window name differs from their menu entry
- Opening Hypermouse after **Quit** turns the mouse bindings back on
- Your bindings are written again once after an update, so improvements apply without re-saving

## 1.1.1 (Linux)

- **Quit** in the tray menu – turns the bindings off and closes the tray icon and the window
  until you log in again or open Hypermouse
- Shorter tray menu: **Open** and **Quit**
- The battery icon no longer shows a broken image when the mouse is fully charged
- Clearer Linux install steps in the README

## 1.1.0

- 🎨 **Lighting (Linux)** – a new tab: leave your lighting alone, one colour for the whole computer,
  or a colour per program. Effects: static, breathing, rainbow and wave, plus ready-made colours.
  Your own lighting is saved first and comes back exactly when you switch it off. Off by default,
  so OpenRGB and Polychromatic keep working. Razer (OpenRazer) and Logitech & more (libratbag).
- 🔋 **Battery (Linux)** – each wireless mouse's name, battery level and plugged in / unplugged
  in the middle of the title bar, updated every few seconds
- Every setting now explains itself when you hover over it – in all languages
- The page name in the title bar is gone (the tabs already show where you are)

## 1.0.1

- Linux: a normal left click could show up as a new button called "Mouse key Choose" (newer python-evdev)

- "Run command / script" is now a normal choice for every button (no need to switch on advanced features)
- macOS: fixed some untranslated texts in the button dialog

## 1.0.0 – first release

- Profiles per program (or for all programs), switching automatically with the focused window
- Actions: common actions, keys and shortcuts, mouse clicks, disable a button
- Advanced: tap/hold, hold down, macros with recorded timing, turbo, type text, scripts,
  hypershift, switch profile, DPI per profile
- Learns your mouse and its buttons; only real mice are listed
- Tray icon, profile notices, emergency stop, export/import, automatic backups
- Linux (GNOME, KDE Plasma, Hyprland, Sway, niri and X11), Windows 10/11 and macOS 13+
- Buttons your mouse sends as keys (budget and MMO mice) show up under "Other buttons"
- English, Svenska, Deutsch, Español, Français, Português (Brasil), Polski, Русский
