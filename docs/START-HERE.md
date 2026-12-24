# How I run the bridge

I use one checkout for the bridge and another for NVIDIA’s controller.
I keep credentials outside both. You can check your setup, open the
dashboard and try the isolated controller test without a model.

## 1. Get the code

Open a terminal in your Linux desktop session with Git and Python 3.11+
installed. If you already have a checkout, open its folder and skip the clone.

```bash
git clone https://github.com/parag25354/noca-linux-bridge.git
cd noca-linux-bridge
git status --short --branch
```

## 2. Check the desktop

```bash
./noca-linux-bridge doctor
./noca-bridge
```

Your default browser opens [the dashboard](http://127.0.0.1:8765/). Keep the terminal
running. Use **Diagnostics** to check the desktop, compositor, portals,
PipeWire plug-in and controller. If the port is busy, use
`./noca-bridge --port 0` and follow the address it prints.

**Fedora KDE** needs the KDE portal backend. **Arch KDE** uses the same
session engine and different package names. Check the proposed package
list in doctor and review [installation by distribution](INSTALL.md)
before installing anything. If the terminal shows missing imports, activate
your Python environment in that terminal. Start the bridge again.

To run it from any directory, put a shortcut in your user bin folder.
Run this once in the checkout and keep the project in place.

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/noca-bridge" "$HOME/.local/bin/noca-bridge"
export PATH="$HOME/.local/bin:$PATH"
noca-bridge --help
```

If you use a Python virtual environment, activate it before launching.
If the shortcut already exists, check its target first. To remove it,
unlink just the shortcut you created. For a terminal-only run use
`noca-bridge --no-browser`. Use Ctrl+C to stop the server.

## 3. Prove sharing and isolated input separately

- Use **Screen only** first. Close private windows, click **Connect**,
  approve one whole monitor and check its dimensions. Stop, then reconnect
  and cancel the chooser. Sharing should close.
- Follow [controller test setup](INSTALL.md#controller-test) to clone
  the pinned upstream source into a sibling directory. Activate the test
  environment, export PYTHONPATH and run `./noca-linux-bridge test`.
  Expect one verified click and the phrase `noca` inside a temporary X11 display.
- Keep real input tests on a disposable graphical session. The fixed
  [KDE form exercise](../README.md#try-the-real-kde-cursor-on-the-brave-demo)
  uses a real pointer, an English visual matcher and fictional data.
  It stops on uncertainty and never submits. A website may observe edits
  before submission. Stop at the KDE sharing indicator if focus changes.
- Run [recovery checks](TESTING.md) and record results in the
  [compatibility matrix](MATRIX.md). Review [troubleshooting](TROUBLESHOOTING.md)
  before making changes. A model and a full agent require [separate setup](NOCA.md).

## 4. Develop and check changes

From the source folder, using a Python environment with GI, Pillow, GStreamer
and the controller setup from step 3, run the following.

```bash
git switch -c change/my-fix
python -B -m unittest discover -s tests
PYTHONPATH=. python tests/gui_smoke.py
node --check noca_bridge/web/app.js
bash tests/upstream.sh ../noca-test
git diff --check
```

Some tests use local HTTP sockets. Check the skip count for missing optional
dependencies. The synthetic KDE suite additionally uses NumPy, SciPy,
Tesseract English language data, DejaVu Sans and the native Brave icon.
Use a disposable machine for hardware tests and a separate checkout for
the development patch. [Architecture](ARCHITECTURE.md) explains backend
contracts and capability checks. [Contributing](../CONTRIBUTING.md) explains
attribution and upstream policy.

## 5. Save changes safely

Read [Security](../SECURITY.md) before sharing evidence. Keep AI provider
keys, billing details, account data, images, private endpoints, browser
profiles, local models and personal file paths outside Git. A private repo
still sends tracked content to GitHub. Ignoring files does not remove
previously committed copies. Inspect the history locally before the first push.
If a secret ever entered Git, revoke it first and clean the history before
uploading. Use a GitHub no-reply commit address.

```bash
git status --short
git diff
git add -p
git diff --cached --stat
git diff --cached --check
git diff --cached
git commit -m "Describe the exact change and its test"
```

Stage any intended new file by name after inspecting it. Never publish raw
traces. Only post redacted reports. Keep a security issue private and
follow [SECURITY.md](../SECURITY.md).

## 6. Push to your own copy

For a public contribution, fork the repository, clone your fork, then
push your feature branch and open a pull request. For a **private backup**
create an independent repository instead. From a fresh clone of this project,
review your history and run these commands once with GitHub CLI:

```bash
gh auth login --web
git remote rename origin upstream
gh repo create noca-linux-bridge-backup --private --source=. --remote=origin
git remote get-url origin
```

Confirm the destination is your own backup before running this block.

```bash
test "$(gh repo view --json visibility --jq .visibility)" = PRIVATE && git push -u origin HEAD
```

Choose **Actions → Linux bridge → Run workflow** to run the manual checks
in a repository you administer. Only run revisions you trust.

## 7. Update, build or roll back

Stop sharing before switching versions. On a clean main branch run
`git pull --ff-only`. Rerun doctor and the isolated check. For a reversible
source rollback, use `git worktree add --detach ../bridge-previous COMMIT`
with a known good commit and launch from that directory. For local builds
use [distribution instructions](DISTRIBUTION.md). Native removal and patch
rollback are in [Install](INSTALL.md). Check [STATUS.md](../STATUS.md) for
the first unverified hardware step.
