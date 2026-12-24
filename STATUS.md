# Development checkpoint

## 1 • Feasibility

Compared `git rev-parse HEAD` on the supplied checkout and a clean
`git clone --no-hardlinks` with `git ls-remote https://github.com/NVIDIA/NOCA.git HEAD`.
The supplied reference matches. Inspected issue #81 and recent pull requests
(including #109 repaint and #38 provisioning). Linux constructs X11 directly.
Readiness requires cursor position, preflight, input, desktop identity and
semantic workers. Portal grants alone cannot establish readiness. External
PRs are closed by upstream policy. Next step is an opt-in factory and a
session-scoped portal adapter. No publication or host installation.

## 2 • Controller and engine

`git apply --check patches/0001-portal.patch` from a separate clean clone
(using the absolute patch filename) passed. Applied only there. Added the
opt-in capture factory, portal and PipeWire session, geometry mapper,
disposable fixture and prompt-free doctor. Fedora 44 KDE Wayland read-only
probe found KWin, ScreenCast v5 and RemoteDesktop v2 with monitor,
embedded cursor and both devices offered. No grant was requested.

With the test venv active and the clean clone's controllers and bridge root
on PYTHONPATH, ran these commands from the bridge root.

- `python -m unittest discover -s tests` passed 20 cases, including simulated
  controller dispatch and actual GStreamer sample decoding.
- `python -m pytest -q -p no:cacheprovider "$NOCA"/controllers/computer_controller/tests/{test_linux_visual_adapter,test_visual_pipeline_smoke,test_visual_transforms,test_physical_input_authority}.py`
  passed 115 tests and 116 subtests. One pytest dependency deprecation.
- `env -u DISPLAY -u WAYLAND_DISPLAY -u DBUS_SESSION_BUS_ADDRESS python -c 'from noca_bridge.isolated import isolated; print(isolated())'`
  passed on a private Fedora Xvfb display with real XTest and real NOCA adapter.
  The test used a workspace Xvfb binary and Qt virtual environment.
- Broad HTTP run stalled after 74 progress dots. Investigate separately.
  Python 3.14 needed newer Pydantic than the upstream test pin.

Next is desktop UI and package lifecycle tests. Hardware grants and agent
readiness remain open. No agent, service or model started.

## 3 • Setup

Added common CLI actions, Qt 6 setup, Stop/reconnect, diagnostics, desktop
assets and native packaging recipes. Ran the Qt window with
`QT_QPA_PLATFORM=offscreen python -m noca_bridge gui` via a timed smoke driver,
cycling all three themes and waiting for setup completion. Passed.
Reran `python -m unittest discover -s tests` and the private X11 check. Passed.
Pinned Python 3.12 and a clean HOME resolved the Python 3.14 contract mismatch.
With local sockets available the four preceding upstream modules plus
`test_http_surface.py` passed 145 tests and 133 subtests in 3.43 s, with
17 fork deprecation warnings. Next action is native packaging.

First RPM run used the system temporary path, which was read-only in the
builder. Redirected rpmbuild temporary files into the disposable build tree.

## 4 • Consent, integration and packaging

Typed mock requests cover cancellation at each step, actual device masks,
capture-only sharing, combined calls and revocation. `python -m unittest
discover -s tests` passed 23 checks. `PYTHONPATH=. python tests/gui_smoke.py`
passed offscreen. Added a pure-Wayland scheduler key. `python tests/startup.py`
passed with patched NOCA, a mock grant, no DISPLAY and a private HOME. Startup,
restricted readiness and shutdown verified. No active desktop was shared.

Downloaded the official Linux v0.0.2 CLI and controller archives to scratch.
Compared both SHA-256 values with GitHub release metadata. Ran `noca version`,
`noca vm add local --help` and `bash -n noca-host-setup.sh`. All passed.
Registration needs an isolated provisionable target. See docs/NOCA.md.

Initial native packages built using workspace tools. Rootless rpm --root
required chroot, so a private database with a relocated /usr was used.
The unprivileged Debian fixture needed fakeroot. The first Arch job used
Fedora makepkg's gzip convention. Rebuild with Arch's zstd convention,
test the package databases, refresh checksums and check the release tree.

## 5 • Monitor scoping and release candidate

Exposed screen geometry and one observe-only monitor descriptor with a random
generation. Rejected stale display selections. Added serialized portal health
polling to the controller. Repeated the guarded command in tests/upstream.sh
in an empty HOME on a detached checkout. 145 upstream tests and 133 subtests
passed, plus startup, shutdown and three controller fixture tests at this stage.
The final suite includes one more monitor-scope test. The private Arch
pacman database installed and removed the zstd package. RPM and DEB disposable
databases also passed. Build metadata needs checking as the builder runs Fedora.
Next action is final archive verification and isolated reinstallation.

## 6 • Release verification

`bash tests/upstream.sh "$NOCA"` passed on another clean clone at the pin.
145 tests, 133 subtests, 17 deprecation warnings and four bridge contract tests
passed. The private HTTP client needed local sockets. The test environment had
a fresh HOME without desktop variables. The combined suite passed 24 tests.
`PYTHONPATH=. python tests/gui_smoke.py` passed. All GUI tests were offscreen.

`desktop-file-validate data/*.desktop` passed. `appstreamcli validate --no-net
data/*.xml` reported one missing homepage. The project has no published
URL yet. The local AppStream draft and external PR remain unpublished.
Moved Arch build metadata to an anonymous temporary build directory. Set
a neutral RPM builder hostname. Final action is to rebuild and hash.
