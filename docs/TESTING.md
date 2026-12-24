# Verify the desktop

## Quick Fedora KDE hardware check

1. Close private windows. Open the bridge and select **Check Setup**.
   Look for Wayland, KWin, ScreenCast and PipeWire. The portal can be idle
   before the first connection.
2. Choose **Wayland · capture only** and **Connect**. Pick one whole monitor.
   Look for fresh dimensions, then press **Stop**. No input occurs.
3. Press **Reconnect** and select the second monitor if present. Compare
   frame sizes. Stop again. Cancel the next request to check denial handling.
4. If desired, select **Wayland · combined portal** and connect once. Inspect
   mouse and keyboard grants. Stop. The setup screen only checks grants.
5. Copy the diagnostics and record which steps passed. Include only resolution,
   scale, orientation and the coarse grant results.

The launcher never runs desktop input in this sequence.

## End-to-end adapter fixture

Use the controller environment described in [Install](INSTALL.md). The private
X11 test command is `./noca-linux-bridge test`. A server-selected display,
a fresh Xauthority cookie, an empty home directory and a separate runtime
directory isolate the fixture. A full desktop window manager is unnecessary
for this check. Native NOCA handles all capture and XTest operations.

For actual Wayland dispatch, set up a disposable single-monitor Wayland VM.
Use 100% scale and at least 960 × 720 pixels. Enable a working locker inside
that VM. Run `./noca-linux-bridge test --wayland-vm` in the VM terminal.
Read the local confirmation. Grant one whole monitor plus keyboard and mouse
in the portal. Keep the full-screen test window focused. Press Escape to stop.
Do not interact with the test window while the test runs. The only automated
actions are one button click and typing `noca`. The field and counter change
the on-screen challenge. The controller captures again to verify the change.
Any focus loss, ambiguous target or missing input grant stops the test.

The VM path exercises the controller adapter and physical lease directly.
The scheduler binding is local to the fixture. There is no HTTP, model,
OpenShell or agent in this test.

## Interruption runs

Use a new test per failure. Deny the portal, grant capture only, revoke via
the desktop sharing indicator, lock and unlock, resize, hotplug a second
screen or change scale. Expect sharing to stop when the guard or stream
changes. Verify no action repeats. Take a new observation after explicit
reconnection. With static content the frame check can time out. Animate the
test window or move the pointer inside the VM before capture.

For mixed monitors, repeat the frame check with each selected individually
at 100%, 125% and 150%, with a left or upper neighbor and a portrait output.
Record the monitor geometry separately from the pixel dimensions. Mark
unobserved cases Untested. Any unexpected input means stop, close the session
and report the failure privately.

## Automated checks

Run `python -m unittest discover -s tests` from the source directory.
Use a system Python with GI, GStreamer and Pillow. Set PYTHONPATH as in the
installation guide to include controller tests. Run `PYTHONPATH=. python tests/gui_smoke.py`
for a local offscreen Qt smoke check. For CI use a clean checkout and
`bash tests/upstream.sh ../NOCA`. This script applies the patch only to a
new temporary clone and uses the interpreter in PATH.
