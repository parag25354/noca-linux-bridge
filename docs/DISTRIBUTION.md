# Packaging and distribution

Use `bash packaging/build.sh rpm deb arch` at a clean, committed revision.
By default the job writes to dist. Override OUT_DIR for a fresh directory.
It needs git, Python, gzip, tar, rpmbuild, dpkg-deb and makepkg. Each format
can be built separately on its target distro. Read the PKGBUILD before
running makepkg. The release PKGBUILD is pinned to the accompanying tarball.
Source archives are created from the Git tree and omit repository metadata.

Install paths are /usr/bin, /usr/share/noca-linux-bridge, the desktop menu,
scalable icon and AppStream directories. Packages contain no systemd unit,
policy rule, setuid file, installation script or update daemon. Dependencies
come from the native package manager. Verify released checksums, version and
application launch in a disposable installation of each distribution.
The local package-database tests bypassed dependency solving to isolate files,
launchers and removal. Repeat on fresh target systems before a stable release.

## Discover and Flatpak

KDE can discover the local RPM through its package backend. Native AppStream
metadata alone does not publish a catalog. The application identifier is
provisional until maintainers control the corresponding public namespace.
An AppImage would need a tested Qt, GI and GStreamer runtime compatible with
host graphics drivers. Including upstream X11 controller dependencies would
also require license and binary review. The current single-download target is
the native installer per distribution.

A restricted Flatpak could use the portal's own D-Bus connection and the
returned PipeWire FD, with Wayland and render access. The current lock
checks require permitted screen saver queries. The private Xvfb exercise
and source controller import require a native environment. No unrestricted
host filesystem, session bus, input devices, system bus or host-command
interface should be added. This build ships no separate service or IPC.
A future sandbox build should omit the host exercise or ship a self-contained
isolated test. Any host integration would need a separately packaged
per-user helper, caller validation and a single-use authenticated capability
that cannot authorize arbitrary target coordinates or shell commands.

Hold Flathub submission until a real project namespace, public sources,
screenshots of the fixture, maintainership, issue tracker, sandbox-safe
lock handling, verified runtime dependencies and portal tests exist.
The native metadata, icon, desktop file and descriptions are included for
review. A placeholder manifest that points to an unpublished repository
would be unusable. No store listing or public repository was created.

## Metadata before publication

`desktop-file-validate data/*.desktop` passes. Offline AppStream validation
reports one missing homepage. Use the actual project URL after ownership
and publication approval. Run `appstreamcli validate --no-net data/*.xml`
again before submitting metadata to a catalog. The source and menu launcher
can be tested locally before there is a project homepage.

For a local release, use a generic temporary build directory outside personal
paths. Arch embeds its build directory in .BUILDINFO. Inspect the archive and
the generated package database records. Sign only with the project owner's
release credentials after review.
