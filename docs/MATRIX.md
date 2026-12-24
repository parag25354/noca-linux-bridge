# Compatibility and evidence

Passed means an executed check met its documented criterion. Failed means a
check was attempted and missed the criterion. Untested also includes missing
permissions, unavailable hardware and unimplemented paths. A grant alone
cannot prove delivery.

## Desktop checks

| Distribution | Desktop | Protocol | Capture | Mouse | Keyboard | Recovery |
| --- | --- | --- | --- | --- | --- | --- |
| Fedora 44 | Plasma 6 / KWin | Wayland | Passed | Passed (panel click) | Untested | Untested |
| Arch | Plasma 6 | Wayland | Untested | Untested | Untested | Untested |
| Fedora 44 | Private Qt fixture on Xvfb | X11 | Passed | Passed | Passed | Untested |
| Fedora 44 | Plasma | X11 | Untested | Untested | Untested | Untested |
| Arch | Plasma | X11 | Untested | Untested | Untested | Untested |
| Ubuntu | GNOME | Wayland | Untested | Untested | Untested | Untested |
| Debian | GNOME | Wayland | Untested | Untested | Untested | Untested |
| Debian | Xfce | X11 | Untested | Untested | Untested | Untested |
| openSUSE | Plasma | Wayland | Untested | Untested | Untested | Untested |
| Mint | Cinnamon | X11 | Untested | Untested | Untested | Untested |
| Mint | Cinnamon | Wayland | Untested | Untested | Untested | Untested |
| Arch | Sway | Wayland | Untested | Untested | Untested | Untested |
| Arch | Hyprland | Wayland | Untested | Untested | Untested | Untested |

Fedora 44 KDE read-only discovery **Passed**. KWin and XWayland were
distinguished. ScreenCast 5 and RemoteDesktop 2 offered a monitor, embedded
cursor, pointer and keyboard. The lock interface was readable. The test
requested no screen or input permission. Versions indicate interface levels.
A later user-approved session returned a frame. KDE acknowledged a move and
click on the detected Brave icon. Address verification stopped the live run
before any typing. The panel click alone does not establish correct tab focus.
The five completed edits used a synthetic form. See [the checkpoint](../STATUS.md).

## Component evidence

| Check | Environment | Result |
| --- | --- | --- |
| Native Linux visual capture, pointer, text, fresh screenshot | Private Xvfb 960 × 720, no window manager, pinned source adapter | Passed |
| Capture, pointer, keyboard round trip | Real NOCA adapter contracts, synthetic transport and frames | Passed |
| Combined session, partial grant, denial, session closed | Mock portal with typed GLib messages | Passed |
| PipeWire stream target and portal FD on hardware | KDE | Untested |
| Buffer conversion and row padding | Real GStreamer test pattern | Passed |
| Origins, edges, fractional scales and oriented frame dimensions | Deterministic simulation | Passed |
| Observation expiry, uncertain event, timeout, lock and revocation handling | Simulated transport | Passed |
| Real hotplug, lock and unlock, suspended GPU or stream | Physical displays | Untested |
| NOCA HTTP and visual regressions | Patched source, default branch of factory | Passed |
| CLI version and VM subcommand discovery | Official v0.0.2 Linux amd64 executable | Passed |
| Actual privileged target provisioning | Clean VM with Docker and registrable target | Untested |
| Authenticated agent task through the Wayland controller | Full stack | Untested |

## Packaging

| Build | Archive | Isolated install and removal | Fresh distro dependency resolution |
| --- | --- | --- | --- |
| RPM, noarch | Passed | Passed | Untested |
| Debian, all | Passed | Passed | Untested |
| Arch, any | Passed | Passed | Untested |
| Source ZIP and tar.gz | Passed | Passed | Untested |
| Flatpak and AppImage | Untested | Untested | Untested |

Submit reports with the bridge version, controller ref, distribution, desktop,
protocol, monitor arrangement, grant flags, and one outcome for each column.
Keep hostnames, usernames, monitor serials and private images out of reports.


These are package-manager fixture tests on a Fedora host using unprivileged
workspace tools. RPM used a temporary database and relocated prefix. dpkg
and pacman used fake ownership and new roots. Each transaction launched
the installed version command and doctor then removed the layout. These
checks bypassed dependency solving. Arch metadata reflects the disposable
builder. Validate dependencies and GUI integration on native target images.
