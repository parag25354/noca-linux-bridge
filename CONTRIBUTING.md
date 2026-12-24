# Contribute

Read the [architecture](docs/ARCHITECTURE.md). Start with a reproducible
issue or a small backend test. Keep system detection and package hints
separate from the shared action engine. Report mouse, keyboard and capture
independently. New backend code must stop on target uncertainty.

Run `python -m unittest discover -s tests`, `PYTHONPATH=. python tests/gui_smoke.py`
and the checks in [TESTING](docs/TESTING.md). Never use a developer desktop
for input automation. Use a disposable session with a hard stop. Keep test
artifacts in temporary directories. Add static simulated facts without
publishing a real monitor identity.

Use Apache-2.0-compatible code, preserve attribution, mark upstream
modifications and document dependency changes. Check the upstream contribution
policy before any submission. Keep the draft local while external PRs are
closed. Review [security guidance](SECURITY.md) before reporting a vulnerability.

Metainfo XML is dedicated to the public domain under CC0-1.0. The rest of
this bridge uses Apache-2.0. No controller distribution is vendored.
