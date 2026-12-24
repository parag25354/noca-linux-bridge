# My setup guide

I keep this repo private while I test the bridge. I use one folder for
the bridge, a separate copy of NVIDIA's controller for tests and a third
location outside both repos for credentials. The bridge works without a
model for every check below.

## 1. Get the code

Install Git, GitHub CLI and Python 3.11 or newer. On Fedora, check
`git --version`, `gh --version` and `python3 --version`. Use a normal
terminal inside your graphical session. If you already have the repo, skip
the clone and open its directory.

```bash
gh auth login --web
gh repo clone YOUR_GITHUB_USERNAME/noca-linux-bridge
cd noca-linux-bridge
gh repo view --json visibility --jq .visibility
git remote -v
git status --short --branch
```

Replace YOUR_GITHUB_USERNAME with the account that owns your copy.
Expect PRIVATE. Stop if the destination or visibility is unexpected.
To back up a clean local project for the first time, see step 6.

## 2. Check the desktop

```bash
./noca-linux-bridge doctor
./noca-linux-bridge web
```

Open [the local dashboard](http://127.0.0.1:8765/). Keep the terminal
running. Use **Diagnostics** to check the desktop, compositor, portals,
PipeWire plug-in and controller. If the port is busy, use
`./noca-linux-bridge web --port 0` and follow the address it prints.

**Fedora KDE** needs the KDE portal backend. **Arch KDE** uses the same
session engine and different package names. Check the proposed package
list in doctor and review [installation by distribution](INSTALL.md)
before installing anything. If the terminal shows missing imports, activate
your Python environment in that terminal. Start the bridge again.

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
traces. Keep issues and pull requests in this private project. Use a feature
branch and a private review before merging changes into main.

## 6. Push privately

For an existing origin, verify its owner and privacy first. To create a
private copy from a local-only repo with no origin, run this once instead.

```bash
gh repo create noca-linux-bridge --private --source=. --remote=origin
```

Check the actual destination before each push.

```bash
git remote get-url origin
test "$(gh repo view --json visibility --jq .visibility)" = PRIVATE || exit 1
git push -u origin HEAD
git rev-parse HEAD
git ls-remote origin "refs/heads/$(git branch --show-current)"
```

The two commit IDs should match. Check the private badge and access list
on GitHub. The workflow is manual to avoid sending every push to hosted
runners. To run CI, review the workflow and dependencies first, then choose
**Actions → Linux bridge → Run workflow** in your own private repository.
Only run trusted revisions. Avoid enabling repository secrets or public Pages.

## 7. Update, build or roll back

Stop sharing before switching versions. On a clean main branch run
`git pull --ff-only`. Rerun doctor and the isolated check. For a reversible
source rollback, use `git worktree add --detach ../bridge-previous COMMIT`
with a known good commit and launch from that directory. For local builds
use [distribution instructions](DISTRIBUTION.md). Native removal and patch
rollback are in [Install](INSTALL.md). Check [STATUS.md](../STATUS.md) for
the first unverified hardware step.
