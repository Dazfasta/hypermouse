#!/usr/bin/env bash
# Hypermouse installer for any Linux distribution.
#
#   curl -fsSL https://raw.githubusercontent.com/Dazfasta/hypermouse/main/install.sh | bash
#   ./install.sh --uninstall
#
# Installs the dependencies with your package manager, the xremap "full" build (works on every
# desktop) if xremap is missing, Hypermouse itself under /usr/local, and on GNOME the xremap
# GNOME Shell extension. Run it as your normal user – it asks for sudo when needed.
set -euo pipefail

REPO="Dazfasta/hypermouse"
BRANCH="main"
PREFIX="/usr/local"

say()  { printf '\033[1;35m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*"; }
die()  { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] && die "Run this as your normal user (not root). It uses sudo when needed."
command -v sudo >/dev/null || die "sudo is needed."

SUDO="sudo"
make_args=(PREFIX="$PREFIX" UDEVDIR=/etc/udev/rules.d UNITDIR=/etc/systemd/user)

if [ "${1:-}" = "--uninstall" ]; then
  say "Removing Hypermouse"
  systemctl --user disable --now hypermouse.service hypermouse-tray.service 2>/dev/null || true
  tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
  curl -fsSL "https://github.com/$REPO/archive/refs/heads/$BRANCH.tar.gz" | tar -xz -C "$tmp" --strip-components=1
  $SUDO make -C "$tmp" "${make_args[@]}" uninstall
  say "Done. Your profiles are kept in ~/.config/hypermouse (delete it to remove them too)."
  exit 0
fi

# ---------- 1. dependencies ----------
say "Installing dependencies"
if command -v pacman >/dev/null; then
  $SUDO pacman -S --needed --noconfirm python python-gobject gtk4 libadwaita gtk3 python-evdev python-yaml \
    libnotify libayatana-appindicator unzip curl make
elif command -v apt-get >/dev/null; then
  $SUDO apt-get update
  $SUDO apt-get install -y python3 python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 gir1.2-gtk-3.0 python3-evdev \
    python3-yaml libnotify-bin unzip curl make
  $SUDO apt-get install -y gir1.2-ayatanaappindicator3-0.1 || warn "No tray library found – the tray icon is optional."
elif command -v dnf >/dev/null; then
  $SUDO dnf install -y python3 python3-gobject gtk4 libadwaita gtk3 python3-evdev python3-pyyaml libnotify \
    unzip curl make
  $SUDO dnf install -y libayatana-appindicator-gtk3 || warn "No tray library found – the tray icon is optional."
elif command -v zypper >/dev/null; then
  $SUDO zypper --non-interactive install python3 python3-gobject python3-gobject-Gdk typelib-1_0-Gtk-4_0 \
    typelib-1_0-Adw-1 typelib-1_0-Gtk-3_0 python3-evdev python3-PyYAML libnotify-tools unzip curl make
  $SUDO zypper --non-interactive install typelib-1_0-AyatanaAppIndicator3-0_1 || warn "No tray library found – the tray icon is optional."
else
  warn "Unknown package manager. Install these yourself: Python 3, PyGObject, GTK 4, libadwaita, GTK 3,"
  warn "python-evdev, PyYAML, libnotify (notify-send), unzip, curl, make."
fi

# Hypermouse needs libadwaita 1.5+ (Ubuntu 24.04+, Fedora 40+, Debian 13+, Arch, openSUSE Tumbleweed …)
adw=$(python3 -c 'import gi; gi.require_version("Adw","1"); from gi.repository import Adw; print(Adw.get_major_version()*100+Adw.get_minor_version())' 2>/dev/null || echo 0)
if [ "$adw" -lt 105 ]; then
  die "Your distribution's libadwaita is too old (need 1.5 or newer, e.g. Ubuntu 24.04+, Fedora 40+, Debian 13+)."
fi

# ---------- 2. xremap ----------
if command -v xremap >/dev/null; then
  say "xremap is already installed ($(xremap --version 2>/dev/null || echo '?'))"
else
  arch=$(uname -m)
  case "$arch" in x86_64|aarch64) ;; *) die "No xremap build for $arch – install xremap yourself." ;; esac
  say "Installing xremap (full build, works on every desktop)"
  tmpx=$(mktemp -d)
  curl -fsSL -o "$tmpx/xremap.zip" "https://github.com/xremap/xremap/releases/latest/download/xremap-linux-$arch-full.zip"
  unzip -q -o "$tmpx/xremap.zip" -d "$tmpx"
  $SUDO install -m755 "$tmpx/xremap" "$PREFIX/bin/xremap"
  rm -rf "$tmpx"
fi

# ---------- 3. Hypermouse ----------
say "Installing Hypermouse"
here=$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)
if [ -n "$here" ] && [ -f "$here/src/hypermouse.py" ] && [ -f "$here/Makefile" ]; then
  src="$here"
else
  src=$(mktemp -d); trap 'rm -rf "$src"' EXIT
  curl -fsSL "https://github.com/$REPO/archive/refs/heads/$BRANCH.tar.gz" | tar -xz -C "$src" --strip-components=1
fi
$SUDO make -C "$src" "${make_args[@]}" install
$SUDO udevadm control --reload-rules 2>/dev/null || true
$SUDO udevadm trigger --subsystem-match=input --subsystem-match=misc --subsystem-match=hidraw 2>/dev/null || true
$SUDO modprobe uinput 2>/dev/null || true
echo uinput | $SUDO tee /etc/modules-load.d/hypermouse-uinput.conf >/dev/null
# MMO mice: the side keypad is a keyboard device, which needs the input group
if ! id -nG "$USER" | tr ' ' '\n' | grep -qx input; then
  $SUDO usermod -aG input "$USER" && warn "Added you to the 'input' group (for MMO side buttons)."
fi
systemctl --user daemon-reload || true

# ---------- 4. desktop extras ----------
desk=$(echo "${XDG_CURRENT_DESKTOP:-}" | tr '[:upper:]' '[:lower:]')
if [[ "$desk" == *gnome* ]] && command -v gnome-extensions >/dev/null; then
  if ! gnome-extensions list 2>/dev/null | grep -qx 'xremap@k0kubun.com'; then
    say "Installing the xremap GNOME Shell extension"
    ver=$(gnome-shell --version | grep -oE '[0-9]+' | head -1)
    url=$(curl -fsSL "https://extensions.gnome.org/extension-info/?uuid=xremap@k0kubun.com&shell_version=$ver" \
          | python3 -c 'import json,sys; print("https://extensions.gnome.org"+json.load(sys.stdin)["download_url"])' 2>/dev/null || true)
    if [ -n "$url" ]; then
      tmpe=$(mktemp -d); curl -fsSL -o "$tmpe/ext.zip" "$url"
      gnome-extensions install --force "$tmpe/ext.zip" && rm -rf "$tmpe"
      gnome-extensions enable xremap@k0kubun.com 2>/dev/null || true
    else
      warn "Install the xremap extension yourself: https://extensions.gnome.org/extension/5060/xremap/"
    fi
  fi
  gnome-extensions list 2>/dev/null | grep -q appindicator || \
    warn "For the tray icon on GNOME, install the 'AppIndicator and KStatusNotifierItem Support' extension."
fi
if [[ "$desk" == *kde* ]] && ! command -v kdotool >/dev/null; then
  warn "Tip for KDE: install kdotool so you can pick programs from your open windows (optional)."
fi

say "Done! Log out and in again, then open Hypermouse from your app menu."
