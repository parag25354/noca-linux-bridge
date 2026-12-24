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

## 7 • Local delivery

Completed the factory, adapter proof, Qt and CLI, docs, metadata, CI and unsigned
release candidate. Source lives in this independent Git repository.
Commands below use the workspace-only package tools on PATH. From the
repository, set OUT_DIR to a fresh destination and TMPDIR to /tmp.

- `bash packaging/build.sh rpm deb arch` passed after choosing a fresh output
  directory. pacman queried an isolated database. Upstream archives and
  build tools stay outside the release.
- `bash tests/packages.sh "$OUT_DIR"` passed. Extracted the native payloads
  and ZIP, ran --version and doctor, then removed the disposable trees.
  `sha256sum -c SHA256SUMS` passed all six files.
- Tested RPM with `rpm --dbpath "$root/rpmdb" -i --badreloc --relocate
  "/usr=$root/usr" --nodeps --noscripts --notriggers "$rpm"` and removed
  with `rpm --dbpath "$root/rpmdb" -e --nodeps --noscripts --notriggers
  noca-linux-bridge`. Both passed. The optional inhibition socket was
  unavailable in isolation. For DEB and Arch, `fakeroot bash work/disposable deb`
  and `fakeroot bash work/disposable arch` from the build workspace passed.
  Both installed, ran the launcher and purged their own private roots.
  Native host dependency resolution remains untested.
- `git diff --check`, desktop-file validation, release metadata inspection
  and archive scans passed. `unzip` and tarball extraction retained sources.
  Ran `./noca-linux-bridge test` again from the extracted release with a
  private Xvfb display, pinned NOCA source and X11 authority. Passed.
- Verified the original reference and kept it read-only. No remote push,
  release publication, login changes, system package installation, live
  desktop input, model access or privileged provisioning took place.

**Resume here** — Start with docs/TESTING.md on an isolated Fedora KDE VM.
Prove an approved PipeWire frame, the one-click fixture, revocation and
layout change. Then test Arch KDE. Check the desktop matrix and full
controller health before attempting provisioning. Resolve the AppStream
homepage when a repository URL is approved. Publication awaits owner consent.


## 8 • Local browser controls

Added `./noca-linux-bridge web --port 8765` and browser resources to the
Python and native package layouts. Default access is capture only. Stop
clears the preview, invalidates the session and closes the system grant.
A single tab owns its in-memory preview. Real input remains in Xvfb.

- `PYTHONPATH="$PWD:$NOCA/controllers" python -m unittest discover -s tests`
  passed all 30 tests with loopback sockets available. The six HTTP cases
  use an isolated loopback port, a fake display and two tab identities.
- Exercised the browser at 1440 and 390 pixels in headless Chrome. Opened
  Diagnostics, Activity and Control, changed theme and repeated setup.
  The local Fedora desktop exposed KWin, Wayland and both portal interfaces.
- Used the browser Run test button with the pinned source adapter and a
  private Xvfb server. Passed one click and verified text. A synthetic monitor
  exercised preview, second-tab isolation, Stop, Reconnect and tab close.
- Hardware approval remains with the person at the desktop. Next check is
  Screen only, Connect, approve one monitor, inspect the preview and Stop.
  The live graphical desktop has received no automated input from this work.
  The existing 0.1.0 native builds predate this browser update. Use the
  source dashboard for the new command.


## 9 • Private setup and cursor check

Ran 31 checks with the upstream Python controller on PYTHONPATH. The
synthetic monitor accepted one center movement, rejected a second request and
denied a second tab. A separate Xvfb run passed with the real NOCA adapter.
The live monitor move still requires permission and confirmation in the
sharing tab. Local model routes were prepared in an isolated workspace
outside Git. Google declined API key generation. The next step is for the
owner to review Google AI Studio and supply a key privately. No model
received desktop content. Git has no configured remote and gh has no active
login. The README describes private-only publication after owner review.

Live Fedora KDE: Chrome reached the local page after the public shell
navigation fix. The portal returned an approved PipeWire frame. Chrome's
native confirmation blocked status requests and the watchdog closed the
session. No movement was confirmed. Switched to a six-second inline
confirmation. Reconnect manually to test movement. No action was replayed.

## KDE physical pointer • Brave demo

Implemented a consent-bound, one-shot KDE form exercise with local icon
matching, English OCR, five randomized fictional values and no submit step.
It uses the session's RemoteDesktop and ScreenCast interfaces only. It can
run from the local dashboard or CLI. Use --foreground-only to rule out a
taskbar toggle when the demo is already active.

- Live KDE Wayland, first attempt: no unique panel target, stopped before
  dispatch. Improved matching for downscaled Brave icons.
- Second approved attempt: KDE acknowledged a physical pointer move and
  click at the recognized Brave panel icon. The demo address could not be
  verified after the click. Sharing ended before any keyboard input.
- Foreground-only check: the expected demo address was still unverified.
  No further click or typing. All live sharing ended. No submission.
- PYTHONPATH=".:$NOCA/controllers" python -B -m unittest discover -s tests
  passed 41 cases with local sockets available. The synthetic fixture checks
  selection, five edits, visual readback, missing grants, cancellation,
  ambiguous icons and changed addresses. node --check noca_bridge/web/app.js
  passed. Running source includes the new action. Old releases predate it.

Next: confirm the demo URL and empty fields are visible on a single shared
monitor at 100% browser zoom, run the scoped dashboard task and verify all
five entries. No extension, screenshot upload, cloud inference or public push.

## 10 • Private GitHub setup

Created an empty private GitHub repository and verified visibility before
transferring source. Added docs/START-HERE.md and updated the desktop matrix.
CI now requires a manual start. The source tree has no bundled credentials.
Ran python -B -m unittest discover -s tests with the controller checkout
on PYTHONPATH, a private test environment and loopback sockets. All 41
tests passed. Reviewed file names, no-reply commit metadata and scanned the
reachable Git objects for common credentials, media, and personal paths.
Next check is placement and focus on an isolated Fedora Wayland desktop.


## Browser launcher and publication review

The source now includes a single noca-bridge command, browser auto-open,
--no-browser, free port selection and a black default theme. Captured the
README preview using a synthetic dashboard with an empty monitor. No personal
desktop, files or credentials in the preview.

- python -B -m unittest discover -s tests passed 43 cases with the pinned
  controller checkout and loopback sockets available.
- Headless Chrome verified black on first visit, light theme persistence,
  switching back and a 390 pixel viewport without horizontal overflow.
- appstreamcli validate --no-net data/*.xml passed with the GitHub homepage.
- Manual review covered reachable Git objects and repository metadata.
  CI stays manual. No store submission or native release is part of this update.

Current priority is still an isolated full Wayland run. Treat any
unverified Brave target as a stop and keep the session closed.
