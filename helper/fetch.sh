#!/bin/sh
# No compiler on this computer: takes the tray helper ready-made from the release.  sh helper/fetch.sh OUT
set -e
V=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$(dirname "$0")/../src/hm_common.py")
F="hypermouse-helper-$(uname -m)"
T=$(mktemp); trap 'rm -f "$T"' EXIT
curl -fsSL --max-time 30 -o "$T" "https://github.com/Dazfasta/hypermouse/releases/download/v$V/$F"
install -m755 "$T" "$1/$F"
