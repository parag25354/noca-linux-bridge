# From the bridge to a NOCA task

The bridge itself requires no model or GPU. A shared frame or an accepted event
proves only that stage of the path. The desktop adapter, controller health,
target registration and agent runtime are independent checks.

## What was checked on Linux

The official [v0.0.2 release](https://github.com/NVIDIA/NOCA/releases/tag/v0.0.2)
matches the checkout in UPSTREAM. The release publishes the Linux CLI and
Linux x86_64 and arm64 controller packages and manifests. The amd64 CLI and
x86_64 controller tarballs matched the release asset SHA-256 digests.
Running the CLI from an isolated home returned version 0.0.2. The command
`noca vm add local --help` describes provisioning cached or downloaded
services on the same machine. The packaged prerequisite shell script passed
`bash -n`. It dispatches to APT, DNF or YUM. The Fedora branch requests X11
utilities and D-Bus. Arch's pacman is outside that installer.

This is evidence of a Linux distribution path through the official release.
A real local registration was not performed. It can request privileged package
installation and create services, credentials and target state. The official
visual implementation still rejects a Wayland session. The separate source
patch cannot change the signed bundle.

## For an autonomous run

1. Start with a disposable X11 target, for example the managed Ubuntu 24.04
   Xfce desktop. Use the same upstream release tag across the CLI, controller
   archives and agent metadata. Existing graphical targets require a desktop
   user with a usable DISPLAY, Xauthority, session bus and AT-SPI.
2. Set up Docker and a working Linux engine for managed sandboxes. Check
   `docker info`. Use the supported OpenShell runtime, the correct operator
   account and signature verification. The v0.0.2 requirements list Cosign
   at explicit paths. CLI archive checking and agent-image checks are distinct.
   Multipass is required for managed VM creation. Existing machines use
   separate registration and may require SSH or noninteractive sudo.
3. Configure reachable OpenAI-compatible endpoints for planning and execution
   with forced tool calls. The general model must accept screenshots.
   Verify reachability from the sandbox. A loopback server on the operator
   is a different network endpoint from loopback inside a VM. Keep tokens in
   the supported credential store. The bridge has no model configuration.
4. Follow the official quickstart to create or register the isolated target,
   link it to a sandbox and inspect readiness. Use the authenticated health
   endpoint and one harmless task with an independent success observation.
   Check the target remains interactive. Stop sharing and remove the target
   using the same CLI if you are finished.

For the experimental Wayland source integration see [Install](INSTALL.md).
Its capture provider cannot satisfy full cursor, focus and root requirements.
Managed agent success remains an open milestone.

Primary references: [Requirements](https://github.com/NVIDIA/NOCA/blob/v0.0.2/hosted_docs/docs/quickstart/requirements.mdx),
[CLI guide](https://github.com/NVIDIA/NOCA/blob/v0.0.2/docs/cli/README.md),
[controller deployment](https://github.com/NVIDIA/NOCA/blob/v0.0.2/controllers/docs/deployment.md).
