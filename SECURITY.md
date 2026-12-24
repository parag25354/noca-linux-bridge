# Security

Use the bridge on a trusted test desktop. Screen sharing discloses all
visible information on the chosen monitor, including overlays and notifications.
Only approve a monitor you intend to share. A device grant can affect focus
beyond that monitor. The portal offers no atomic binding between focus
verification and a later key event. Use a clean disposable VM for the
Wayland input fixture. Escape closes the fixture while it has focus.
Use the desktop’s sharing indicator to revoke a session independently.

- Doctor reads OS information, desktop hints, local interfaces and plug-ins.
  It never calls a portal request method. X11 extension inspection opens an
  existing X connection and issues read-only queries.
- Connect uses the desktop dialog. Stop closes the request or session and
  releases the PipeWire resources. Cancellation checks run between bounded
  native calls. A compositor can take time to acknowledge cancellation.
- The GUI requests a temporary grant. It has no general input commands,
  remote listener, restore token, clipboard reader or startup persistence.
  Diagnostics use known strings and numeric capabilities. Clipboard export
  requires an explicit click. No raw exception or environment dump is exported.
- Images, text and device notifications stay in memory. The fixture creates
  an ephemeral Xauthority cookie inside a private temporary directory.
  Crashes, system swap, third-party libraries and external controllers have
  their own data-handling policies.
- The development patch runs in the same process as NOCA's trusted controller.
  The controller may retain artifacts and expose captures to authorized
  callers. Use an isolated target, NOCA transport authentication and a
  restricted network. A GUI grant belongs to the GUI process alone.
- Device events are never replayed. Closing an uncertain session can leave
  partial output. Inspect the test desktop before starting over. Unknown lock
  state, malformed streams and unsupported transformations block the run.

For a suspected vulnerability, stop sharing, preserve the version identifiers
and contact maintainers privately using GitHub Security Advisories if enabled.
For NOCA itself use [NVIDIA's private process](https://github.com/NVIDIA/NOCA/blob/main/SECURITY.md).
Keep credentials, identifiers, screen data and exploit details out of public
issues. Package checksums detect file changes. Authenticating a publisher
requires independently trusted release metadata. These local builds are unsigned.


## Loopback browser mode

The optional web server binds only to 127.0.0.1. Every action requires a
same-origin JSON request, the exact server Host and an in-memory tab key.
Each page generates a new random key. Only the sharing page can read its
frames. Closing that tab asks for immediate cleanup. Loss of its heartbeat
also cancels an outstanding request or stream after 12 seconds, plus any
pending native call timeout. A suspended browser may need to reconnect.
The system sharing indicator remains an independent way to stop a grant.
Desktop consent is renewed on each connection. Screen-only is the default.

The server has no endpoint for direct desktop clicks, shell commands or
keyboard text. The private fixture uses the fixed phrase on a fresh Xvfb
display. The latest JPEG and redacted history stay in RAM. HTTP responses
disable storage. The browser creates no restore token. Use this feature
in a trusted local account. Other processes on the host can reach the port,
read setup and request a system prompt. Do not forward the port or use it
behind a proxy. Ctrl+C in the launching terminal ends the local server.


The optional pointer check requires a live grant in device mode, the same
tab, explicit confirmation and a new frame. Its only destination is the
center of that monitor. The request expires after two seconds. Sharing ends
after one attempt, even when delivery is uncertain. The API accepts no
coordinates, click events, typing, agent instructions or credentials.


## KDE one-shot demo

The optional kde-form action requests a new KDE grant and uses the live
desktop. It recognizes the installed Brave logo near a panel, a visible
FormSmarts demo address, five labels and empty rectangular inputs.
Each action consumes one fresh observation. A cancellation, stale frame,
uncertain field, loss of expected focus evidence or unexpected readback
ends the session. A successful check ends sharing too. All OCR is local.
The device grant is compositor-wide. A popup or a convincing visual imitation
could redirect input because KDE offers no atomic focus lock. The visual
address check is a heuristic. Use only in a trusted, uncluttered session.
No arbitrary keystrokes, destinations or action coordinates are accepted.
Use the standard screen preview for observation alone.
