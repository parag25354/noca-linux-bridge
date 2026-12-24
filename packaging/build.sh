#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
name=noca-linux-bridge
version=$(python3 -B -c 'from noca_bridge import __version__; print(__version__)')
base=$name-$version
out=${OUT_DIR:-"$PWD/dist"}
mkdir -p "$out"
out=$(realpath "$out")
tmp=$(mktemp -d)
# Keep local host names and absolute build paths out of binary packages.
export PACKAGER="Bridge contributors <contributors@users.noreply.github.com>"
trap 'rm -rf "$tmp"' EXIT
git archive --format=zip --prefix="$name/" HEAD >"$out/$base.zip"
git archive --format=tar --prefix="$base/" HEAD | gzip -n >"$out/$base.tar.gz"
tar -xzf "$out/$base.tar.gz" -C "$tmp"
cd "$tmp/$base"
digest=$(sha256sum "$out/$base.tar.gz" | cut -d' ' -f1)
sed "s/SOURCE_HASH/$digest/" packaging/PKGBUILD >"$out/PKGBUILD"
for format in "${@:-source}"; do
    case "$format" in
        source) ;;
        rpm)
            mkdir -p "$tmp/rpm/SOURCES"
            cp "$out/$base.tar.gz" "$tmp/rpm/SOURCES/"
            rpmbuild -bb --define "_buildhost builder.invalid" --define "_tmppath $tmp" --define "_topdir $tmp/rpm" packaging/*.spec
            cp "$tmp"/rpm/RPMS/noarch/*.rpm "$out/" ;;
        deb)
            sh packaging/stage.sh "$tmp/deb"
            install -Dm644 packaging/control "$tmp/deb/DEBIAN/control"
            dpkg-deb --root-owner-group --build "$tmp/deb" "$out/" ;;
        arch)
            mkdir -p "$tmp/arch"
            cp "$out/PKGBUILD" "$out/$base.tar.gz" "$tmp/arch/"
            (cd "$tmp/arch" && PKGDEST="$out" makepkg --nodeps --clean --noconfirm) ;;
        *) exit 2 ;;
    esac
done
(cd "$out" && sha256sum "$base.zip" "$base.tar.gz" PKGBUILD >SHA256SUMS)
for file in "$out"/*.rpm "$out"/*.deb "$out"/*.pkg.tar.*; do
    if [[ -f "$file" ]]; then
        (cd "$out" && sha256sum "${file##*/}" >>SHA256SUMS)
    fi
done
