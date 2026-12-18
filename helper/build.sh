#!/bin/sh
# Builds the small tray helper into OUT.  sh helper/build.sh OUT     (needs gcc, pkg-config, glib2 headers)
set -e
gcc -O2 -s -Wall -o "$1/hypermouse-helper-$(uname -m)" "$(dirname "$0")/hypermouse-helper.c" $(pkg-config --cflags --libs gio-2.0 gio-unix-2.0)
