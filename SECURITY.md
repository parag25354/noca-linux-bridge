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
