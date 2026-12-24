#!/usr/bin/env bash
set -euo pipefail
checkout=$(realpath "$1")
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git clone --quiet --no-local "$checkout" "$tmp/controller"
git -C "$tmp/controller" checkout --detach -q "$(cat UPSTREAM)"
git -C "$tmp/controller" apply --check "$PWD/patches/0001-portal.patch"
git -C "$tmp/controller" apply "$PWD/patches/0001-portal.patch"
export PYTHONPATH="$PWD:$tmp/controller/controllers"
export PYTHONDONTWRITEBYTECODE=1
unset WAYLAND_DISPLAY DISPLAY DBUS_SESSION_BUS_ADDRESS NOCA_LINUX_BRIDGE
python -m pytest -p no:cacheprovider -q "$tmp/controller/controllers/computer_controller/tests/"{test_linux_visual_adapter,test_visual_pipeline_smoke,test_visual_transforms,test_physical_input_authority,test_http_surface}.py
python tests/startup.py
python -m unittest discover -s tests -p test_controller.py
git -C "$tmp/controller" apply --reverse --check "$PWD/patches/0001-portal.patch"
