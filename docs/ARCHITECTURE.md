# Architecture

```mermaid
flowchart TD
  UI[Qt 6 or CLI] --> D[Read only doctor]
  UI --> C[Explicit Connect]
  C --> R[RemoteDesktop plus ScreenCast]
  C --> S[ScreenCast only]
  R --> P[System permission dialog]
  S --> P
  P --> G[Private session and restricted PipeWire FD]
  G --> V[RGB frame in memory]
  V --> O[Single use observation]
  NOCA[Patched NOCA startup] --> W[Capture worker]
  W --> S
  O --> A[PortalAdapter capture]
  F[Isolated fixture] --> L[NOCA lease and validated requests]
  L --> X[Original Linux adapter and XTest on private Xvfb]
  L --> B[Portal fixture executor in disposable Wayland VM]
  B --> O
  B --> I[Granted RemoteDesktop events]
  I --> G
```

## Integration boundary

At the pinned revision, `controllers/computer_controller/core/lifespan.py`
constructs X11VisualNative directly. The Linux visual adapter owns context,
capability, precondition and lease checks. X11 initialization rejects Wayland
before probing XFixes, XRandR and XTest. A DISPLAY supplied by XWayland cannot
provide desktop-wide Wayland authority. The small patch preserves the native
factory and repaint watcher on the default branch. It only selects the injected
adapter on Wayland with the explicit portal flag. No source-code search or
runtime monkey patch is needed on installed machines.

The public factory opens capture-only. The adapter supplies a monitor image
with the contract's embedded cursor flag only when that mode was requested
from an advertised cursor mode. It rejects window scopes. Adapter pixels are
relative to the authorized monitor. NOCA's state pipeline expects composed
cursor evidence. A global cursor position and focus ownership cannot be
inferred from embedded pixels.

The input executor is reserved for the isolated fixture. It honors NOCA's
physical token and validated pointer/keyboard contracts. The fixture supplies
focus and hit-test evidence for its own Qt widgets, one click and the exact
test phrase. The general controller has no trustworthy global cursor,
root enumeration, focus proof or held-input recovery over these portal calls.
Its health service also requires a physical desktop key, semantic workers
and registry readiness. On Linux the existing desktop resource key uses
DISPLAY. The patch does not declare a ready system or loosen those checks.

## Sharing and targeting

The engine requests a combined session when available. It uses only the
device bits returned from Start, and handles devices independently. A user
can choose capture-only before connecting. Cancellation or denial ends the
request. The system dialog selects one complete monitor. Reconnect switches
monitors and drops the old reference. When multiple monitors are approved
unexpectedly, selection fails closed.

The portal supplies monitor position, logical dimensions, node ID and
sometimes a serial. The stream supplies the observed frame width, height and
stride. The center of each frame pixel maps by
`((x + 0.5) * logical_width / frame_width, (y + 0.5) * logical_height / frame_height)`.
The portal wants stream-local coordinates. Desktop reporting alone adds the
signed origin. A portrait monitor uses its displayed width and height.
The rotation field describes an already oriented frame. The bridge rejects
ambiguous aspect ratios and additional crop or affine metadata. The desktop
chooser and compositor are responsible for applying monitor orientation.
No guessed monitor order, GPU-based selection or virtual-desktop stitching.

## Session lifetime

One worker owns the private D-Bus connection, GLib context and PipeWire FD.
The GUI keeps its worker responsive to Stop and shows independent grants.
The controller creates its own session on its own worker. No durable restore
token, helper socket or screen log is used. The portal's Session.Closed,
owner changes, lock status, selected compositor signals, stream errors and
dimension changes invalidate observations. The VM checks Qt display and
focus signals. Backends that cannot confirm unlocked status fail closed.
Identical-resolution rearrangements may be invisible to a compositor's
portal. The isolated VM test exercises controller input. The separately approved
KDE center check and Brave demo use the live pointer. The Brave test also
uses the live keyboard with fixed fictional samples. See [Security](../SECURITY.md).

An observation belongs to one session and expires in two seconds. Each
operation consumes it once. A timeout gets two more capture attempts. A
dead stream requires an explicit new grant. Every event boundary rechecks
the lease and session. Interruption closes the session, even when the
provider's acknowledgement is uncertain. Releases depend on compositor
session teardown after an ambiguous failure. There is no action retry.

## Extend a backend

Implement the transport used by `Session` in a new module. Expose a frozen
`Display`, independent `mouse`, `keyboard` and `embedded` facts, and the
methods `valid()`, `frame()`, `send(kind, *args)` and `close()`. Return an
oriented PIL RGB image from a fresh observation. Raise TimeoutError only for
transient observation gaps. Invalidate on lock, revocation and any layout
ambiguity. Never return true for a device just because an API exists.
Keep desktop-specific signals in the transport. Add tests against the same
state machine, then a disposable desktop result and a matrix row. Handle
new controller features through honest capability negotiation.

References: [RemoteDesktop](https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.RemoteDesktop.html),
[ScreenCast](https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.ScreenCast.html)
and [GStreamer appsink](https://gstreamer.freedesktop.org/documentation/app/appsink.html).
