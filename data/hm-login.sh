#!/bin/sh
# Run by the desktop at login (/etc/xdg/autostart). GNOME and KDE start Hypermouse through systemd's graphical-session.target.
# Cinnamon, XFCE, MATE and others never reach that target, so there Hypermouse is started here instead.
systemctl --user -q is-active graphical-session.target && exit 0
systemctl --user import-environment DISPLAY XAUTHORITY WAYLAND_DISPLAY XDG_CURRENT_DESKTOP XDG_SESSION_TYPE 2>/dev/null
for s in hypermouse-tray.service hypermouse.service; do
    systemctl --user -q is-enabled "$s" 2>/dev/null && systemctl --user restart --no-block "$s"      # only what is switched on in Hypermouse
done
exit 0
