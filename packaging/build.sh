#!/bin/sh
# Builds hypermouse_<ver>_amd64.deb and hypermouse-<ver>-1.x86_64.rpm into OUT (default: dist/).
#   sh packaging/build.sh [OUT] [path/to/xremap]
# The packages carry their own xremap (the "full" build that works on every desktop), because
# Ubuntu, Fedora and openSUSE don't ship it. Without a path it is downloaded from xremap's releases.
# Needs dpkg-deb, rpmbuild, curl, unzip, gcc, pkg-config and the glib2 headers. Used by .github/workflows/packages.yml.
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mkdir -p "${1:-$HERE/dist}" && cd "${1:-$HERE/dist}" && pwd)
APP=io.github.dazfasta.Hypermouse
VER=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$HERE/src/hm_common.py")
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

XR="$2"
if [ -z "$XR" ]; then
  curl -fsSL -o "$TMP/xr.zip" https://github.com/xremap/xremap/releases/latest/download/xremap-linux-x86_64-full.zip
  unzip -q "$TMP/xr.zip" -d "$TMP/xr"
  XR="$TMP/xr/xremap"
fi
curl -fsSL -o "$TMP/xremap-LICENSE" https://raw.githubusercontent.com/xremap/xremap/master/LICENSE

# ---- the files, laid out as on the installed system ----
R="$TMP/root"
make -s -C "$HERE" DESTDIR="$R" PREFIX=/usr install
install -m755 "$XR" "$R/usr/share/hypermouse/xremap"
install -m644 "$TMP/xremap-LICENSE" "$R/usr/share/licenses/hypermouse/xremap-LICENSE"
install -Dm644 /dev/stdin "$R/usr/lib/modules-load.d/hypermouse-uinput.conf" <<CONF
uinput
CONF
install -Dm644 /dev/stdin "$R/usr/share/metainfo/$APP.metainfo.xml" < "$HERE/packaging/$APP.metainfo.xml"
sed -i "s|@VERSION@|$VER|" "$R/usr/share/metainfo/$APP.metainfo.xml"
find "$R" -name __pycache__ -prune -exec rm -rf {} +
chmod -R u=rwX,go=rX "$R"; chmod 755 "$R"/usr/share/hypermouse/hypermouse-helper-* "$R/usr/share/hypermouse/xremap" "$R/usr/bin/hypermouse"

SUMMARY="Give every mouse button a new job, per game and per program"
DESC="Keys, shortcuts, macros, turbo, tap/hold and hypershift on any mouse button. Profiles switch by themselves when you change game or program. Works with any mouse. Comes with xremap."
POST='udevadm control --reload-rules 2>/dev/null || true
udevadm trigger --subsystem-match=input --subsystem-match=misc --subsystem-match=hidraw 2>/dev/null || true
modprobe uinput 2>/dev/null || true'

# ---- .deb (Ubuntu, Linux Mint, Pop!_OS, Debian 13) ----
D="$TMP/deb"
cp -a "$R" "$D"
mkdir -p "$D/DEBIAN"
cat > "$D/DEBIAN/control" <<CTL
Package: hypermouse
Version: $VER
Architecture: amd64
Maintainer: Dazfasta <369660968+Dazfasta@users.noreply.github.com>
Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-4.0, gir1.2-adw-1 (>= 1.5), gir1.2-gtk-3.0, python3-evdev, python3-yaml, libnotify-bin
Recommends: gir1.2-ayatanaappindicator3-0.1, pkexec | policykit-1
Section: utils
Priority: optional
Homepage: https://github.com/Dazfasta/hypermouse
Installed-Size: $(du -sk "$R" | cut -f1)
Description: $SUMMARY
 $DESC
CTL
printf '#!/bin/sh\nset -e\n%s\n' "$POST" > "$D/DEBIAN/postinst"
chmod 755 "$D/DEBIAN/postinst"
dpkg-deb --root-owner-group --build "$D" "$OUT/hypermouse_${VER}_amd64.deb" >/dev/null

# ---- .rpm (Fedora, openSUSE) ----
S="$TMP/rpm"
mkdir -p "$S/SPECS"
cat > "$S/SPECS/hypermouse.spec" <<SPEC
Name:      hypermouse
Version:   $VER
Release:   1
Summary:   $SUMMARY
License:   GPL-3.0-or-later AND MIT
URL:       https://github.com/Dazfasta/hypermouse
Requires:  python3 >= 3.10
Requires:  python3-gobject
Requires: (typelib-1_0-Gtk-4_0 if openSUSE-release)
Requires: (gtk4 or openSUSE-release)
Requires: (typelib-1_0-Adw-1 if openSUSE-release)
Requires: (libadwaita or openSUSE-release)
Requires: (typelib-1_0-Gtk-3_0 if openSUSE-release)
Requires: (gtk3 or openSUSE-release)
Requires:  python3-evdev
Requires:  (python3-PyYAML if openSUSE-release)
Requires:  (python3-pyyaml or openSUSE-release)
Requires: (libnotify-tools if openSUSE-release)
Requires: (libnotify or openSUSE-release)
Requires: (typelib-1_0-AyatanaAppIndicator3-0_1 if openSUSE-release)
Recommends: (libayatana-appindicator-gtk3 or openSUSE-release)
Recommends: (python3-gobject-Gdk if openSUSE-release)
AutoReqProv: no

%description
$DESC

%install
cp -a $R/. %{buildroot}/

%post
$POST

%files
/usr/bin/hypermouse
/usr/share/hypermouse
/usr/share/applications/$APP.desktop
/usr/share/icons/hicolor/scalable/apps/$APP.svg
/usr/share/metainfo/$APP.metainfo.xml
/usr/share/licenses/hypermouse
/usr/lib/systemd/user/hypermouse.service
/usr/lib/systemd/user/hypermouse-tray.service
/etc/xdg/autostart/hypermouse-login.desktop
/usr/lib/udev/rules.d/70-hypermouse.rules
/usr/lib/modules-load.d/hypermouse-uinput.conf
SPEC
rpmbuild --quiet -bb --target x86_64 --define "_topdir $S" --define "_rpmdir $OUT" \
    --define "_build_name_fmt %%{NAME}-%%{VERSION}-%%{RELEASE}.%%{ARCH}.rpm" \
    --define "__brp_mangle_shebangs %{nil}" --define "__strip /bin/true" --define "debug_package %{nil}" \
    "$S/SPECS/hypermouse.spec"
ls -l "$OUT"
