# Draft for NVIDIA • local review only

**Proposed title** — Permit an optional, consent-bound Linux Wayland capture provider

[NVIDIA contribution policy](https://github.com/NVIDIA/NOCA/blob/main/CONTRIBUTING.md)
currently closes unsolicited external pull requests. Keep this proposal offline
until maintainers invite one and the project owner approves publication.
Related discussion: [Wayland issue #81](https://github.com/NVIDIA/NOCA/issues/81).
The issue links a Hyprland-oriented fork. PR #109 concerns Linux repaint timing.
Neither adds a merged combined portal implementation to the pinned release.

## Problem

Linux currently constructs its X11 native adapter directly. That adapter
correctly declines Wayland. A pure Wayland session can also lack a DISPLAY
desktop-resource key. AT-SPI cannot supply compositor pixels or physical input.

## Proposed change

Add an explicit opt-in factory at Linux startup and derive a desktop key from
the interactive Wayland socket in that mode. Use the existing X11 adapter and
repaint path for all other launches. The separate Python adapter asks for
one monitor, keeps the PipeWire grant private and advertises capture only.
The prototype uses an environment flag for source builds. A maintained
upstream variant should use a reviewed configuration field and provider
registration, controller packaging and license inventory updates.

## Evidence and review points

- Applied and reversed the patch in a separate clean checkout.
- Exercised the real Linux visual adapter and physical input authority on Xvfb.
- Exercised combined grant negotiation, denial and adapter dispatch with fakes.
- Confirmed that visual readiness remains false with an incomplete provider.
- Open work includes real KDE/Arch grants, cursor and root facts, reliable
  focus checks, bounded release evidence, wire-level visual commands and a
  full isolated agent task.

Please advise which provider extension point and readiness contract maintainers
prefer for a capture-only Linux provider. The local prototype preserves current
checks. No generated controller bundle, configuration or data is included.
