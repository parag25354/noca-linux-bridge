# Installation

Use a regular user account. The bridge runs on the desktop being shared.
There is no service or startup job. Native packages depend on system libraries.
Package-manager commands below are for manual use with your normal system
authorization. A source run and doctor need no root access.

## Fedora KDE

Use the RPM in the same folder as SHA256SUMS. Run `sha256sum -c SHA256SUMS --ignore-missing`
and check that the specific file says OK. Open the local RPM with Discover
or run `sudo dnf install ./noca-linux-bridge-0.1.0-1*.noarch.rpm`.
Open **NOCA Linux Bridge** from the KDE menu. If monitor selection is missing,
check `xdg-desktop-portal-kde` and the user PipeWire session.

For the source ZIP, extract, open the folder and run `./noca-linux-bridge doctor`.
On Fedora check the proposed dependency list and install missing packages.
Use `./noca-linux-bridge gui` after setup. System PySide6 6.7+ and Python
3.11+ are the intended baseline. You can use a private virtual environment
with access to system GI bindings if your distro lacks PySide6.

## Arch KDE

Use `sudo pacman -U ./noca-linux-bridge-0.1.0-1-any.pkg.tar.zst`.
Alternatively put the release PKGBUILD and matching source tarball in a fresh
folder. Read the PKGBUILD, then run `makepkg -si` as a regular user.
Plasma needs its portal backend. Retain the desktop you already use.

## Debian and Ubuntu

On releases providing Python 3.11+ and PySide6 QtWidgets, run
`sudo apt install ./noca-linux-bridge_0.1.0-1_all.deb`. Check availability with
`apt-cache policy python3-pyside6.qtwidgets`. Older distributions including
Ubuntu 24.04 may need the source method with Qt in a virtual environment.
Use the matching KDE or GNOME portal. Xfce and Cinnamon on X11 use native NOCA.
For openSUSE use the source method. Portal package names can vary by release.

## Controller test

Use a new test folder. The example uses a source extraction named
`noca-linux-bridge` and creates a sibling checkout. Install the system Python
GI, GStreamer, PipeWire, Xvfb and X11 client dependencies for your distro.
Fedora calls the Xvfb package `xorg-x11-server-Xvfb`, Arch uses
`xorg-server-xvfb` and Debian uses `xvfb`.

```sh
cd noca-linux-bridge
git clone https://github.com/NVIDIA/NOCA.git ../noca-test
git -C ../noca-test checkout --detach "$(cat UPSTREAM)"
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install 'PySide6-Essentials>=6.7,<7' python-xlib Pillow
python -m pip install -r ../noca-test/controllers/computer_controller/requirements-test.txt
export PYTHONPATH="$PWD/../noca-test/controllers:$PWD"
./noca-linux-bridge test
```

Use Python 3.12 for the upstream test pins when available. On Fedora's
Python 3.14 a local test used current Pydantic 2.x, FastAPI 0.125,
rfc8785, google-re2, httpx, python-xlib, Pillow and PySide6 Essentials.
The private test imports controller code directly. The pinned checkout
includes test builders. A signed NOCA executable alone cannot run it.
The X11 test works without applying the portal patch.

## Try the integration in a test VM

Use only a clean development checkout at the pinned commit. The supplied
patch changes the controller startup factory. Check it first.

```sh
test "$(git -C ../noca-test rev-parse HEAD)" = "$(cat UPSTREAM)" || exit 1
git -C ../noca-test apply --check "$PWD/patches/0001-portal.patch"
git -C ../noca-test apply "$PWD/patches/0001-portal.patch"
```

Use the source controller in that interactive Wayland session with the above
PYTHONPATH and set `NOCA_LINUX_BRIDGE=portal` only on that process. Its
startup now requests a separate capture-only session. Enter the VM and
approve one monitor. The public adapter requires an embedded cursor. See the
[controller guide](https://github.com/NVIDIA/NOCA/blob/main/controllers/docs/deployment.md)
for authenticated service and certificate setup. The desktop process must
see the correct user bus and session. Do not expose a controller port to a
public network. The bridge is experimental and the full readiness check
will stay false. Use the visual fixture for a local controller-level test.
Upstream signed managed controller bundles omit this source patch.

## Change or remove

Check `noca-linux-bridge --version` and the archive checksums before changing
versions. Stop sharing and close the GUI first.

| System | Upgrade | Rollback | Uninstall |
| --- | --- | --- | --- |
| Fedora | dnf upgrade with the new local RPM | dnf downgrade with the old RPM | `sudo dnf remove noca-linux-bridge` |
| Arch | pacman -U with the new file | pacman -U with the prior file | `sudo pacman -R noca-linux-bridge` |
| Debian | apt install with the new file | apt install --allow-downgrades with the prior file | `sudo apt remove noca-linux-bridge` |
| Source | Extract to a new directory | Open the previous directory | Remove just the extracted folder and its private venv |

To undo the patch on your disposable checkout, run
`git -C ../noca-test apply -R --check "$PWD/patches/0001-portal.patch"`
and then the same command without `--check`. Remove the opt-in variable from
the launch command. No saved grant needs to be deleted.
