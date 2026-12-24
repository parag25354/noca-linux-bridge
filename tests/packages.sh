#!/usr/bin/env bash
# Exercise disposable payloads as a regular user. Never target the running OS.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(realpath "${1:-dist}")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
unset DBUS_SESSION_BUS_ADDRESS DISPLAY WAYLAND_DISPLAY PYTHONPATH
(cd "$out" && sha256sum -c SHA256SUMS)
for file in "$out"/*.rpm "$out"/*.deb "$out"/*.pkg.tar.* "$out"/*.zip; do
    [ -f "$file" ] || continue
    root=$(mktemp -d "$tmp/unpack.XXXXXX")
    case "$file" in
        *.rpm) rpm2cpio "$file" | (cd "$root" && cpio -id --quiet) ;;
        *.deb) dpkg-deb -x "$file" "$root" ;;
        *.zip) unzip -q "$file" -d "$root" ;;
        *.pkg.tar.*) bsdtar -xf "$file" -C "$root" ;;
    esac
    if [[ "$file" = *.zip ]]; then
        script="$root/noca-linux-bridge/noca-linux-bridge"
    else
        script="$root/usr/bin/noca-linux-bridge"
    fi
    test "$("$script" --version)" = "0.1.0"
    "$script" doctor --json >/dev/null
    rm -rf "$root"
    test ! -e "$script"
done
