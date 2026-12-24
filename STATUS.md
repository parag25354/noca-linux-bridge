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
