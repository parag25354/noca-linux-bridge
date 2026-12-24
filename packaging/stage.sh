#!/bin/sh
set -eu
test -n "${1:-}"
test "$1" != /
root="$1/usr"
id=io.github.noca_linux_bridge.Bridge
app="$root/share/noca-linux-bridge"
install -Dm755 noca-linux-bridge "$root/bin/noca-linux-bridge"
install -Dm755 noca-bridge "$root/bin/noca-bridge"
install -Dm644 noca_bridge/*.py -t "$app/noca_bridge"
install -Dm644 noca_bridge/web/* -t "$app/noca_bridge/web"
install -Dm644 LICENSE NOTICE UPSTREAM README.md patches/*.patch -t "$app"
install -Dm644 docs/*.md -t "$app/docs"
install -Dm644 "data/$id.desktop" -t "$root/share/applications"
install -Dm644 "data/$id.svg" -t "$root/share/icons/hicolor/scalable/apps"
install -Dm644 "data/$id.metainfo.xml" -t "$root/share/metainfo"
