# NOCA Linux Bridge

I wanted to try [NVIDIA NOCA](https://github.com/NVIDIA/NOCA) on my Fedora KDE laptop without switching from Wayland to X11. My first goal was pretty simple. Can I get a screenshot, move my actual cursor and type into a field?

## The problem I ran into

[NOCA’s Linux controller](https://github.com/NVIDIA/NOCA/blob/0807956d52a0da2664259973ceb5d1e9122dd00f/controllers/computer_controller/platforms/linux/x11.py) uses X11 to capture the screen and send mouse and keyboard input. On KDE Wayland, it stops before trying any of that. Even when XWayland is running, it can’t give NOCA control over the whole desktop.

I built this bridge so I could stay on Wayland and figure out exactly where things break. I can check what KDE supports, approve one monitor, see a live preview and test the cursor separately. I’m still working on reliable typing and full agent control.

**If this helped you figure out what works on your desktop, please [give the repo a star ⭐](https://github.com/parag25354/noca-linux-bridge).**

**[Setup](docs/START-HERE.md) · [Test results](docs/MATRIX.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [How it works](docs/ARCHITECTURE.md)**

![Black NOCA Bridge dashboard with screen sharing off, session controls and a private input test](docs/images/dashboard.webp)

*I used a simulated desktop for this preview. Sharing starts only after you choose a monitor in the system dialog.*

## What worked on my setup

| Test | What happened |
| --- | --- |
| Fedora KDE · Wayland | I got a live frame through PipeWire. KDE accepted a cursor move and a click on the Brave panel icon. |
| Brave form · Wayland | The address check failed after the click. The bridge stopped before typing anything. |
| Isolated X11 · Xvfb | NOCA clicked once, typed `noca` and verified the result in a new screenshot. |
| Full Wayland agent run | Still open. The controller needs more information about the cursor and the focused window. |

I’m still testing this. [See the full desktop matrix](docs/MATRIX.md) for the difference between hardware checks and simulated tests.

## Run it like a notebook

Open a terminal in your Linux desktop session. You’ll need Git and Python 3.11 or newer. For the first run, I use these commands.

```bash
git clone https://github.com/parag25354/noca-linux-bridge.git
cd noca-linux-bridge
./noca-linux-bridge doctor
./noca-bridge
```

The dashboard opens in your default browser. Keep the terminal open and press **Ctrl+C** to quit. If the browser doesn’t open, follow the local URL printed in the terminal.

To launch it from any directory, run this once inside the project folder.

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/noca-bridge" "$HOME/.local/bin/noca-bridge"
export PATH="$HOME/.local/bin:$PATH"
```

After that, I just run:

```bash
noca-bridge
```

The dashboard starts in black. Use the sun icon to switch to light mode. The server listens on this computer only. If port 8765 is busy, the launcher picks a free port. Use [the install guide](docs/INSTALL.md) for Fedora, Arch, Debian and Ubuntu dependencies.

## What I’d try first

1. **Check setup.** On KDE, look for Wayland, KWin, ScreenCast and PipeWire. This step reads capabilities without asking to share.
2. **Screen only → Connect.** Close any private windows first. Pick one monitor in the system dialog. Check that the preview and resolution look right, then press **Stop**.
3. **Private input test → Run test.** Set up the [pinned controller and Xvfb](docs/INSTALL.md#controller-test) first. The click and typing happen inside a disposable desktop.
4. **Screen + devices.** Check the mouse and keyboard grants separately. The separate cursor check moves the pointer once and ends sharing.

I run the dashboard and tests without an API key or a model. I used ChatGPT and LM Studio with Qwen and several other models to help me build and debug this project. For a full agent task, see [NOCA setup](docs/NOCA.md).

## Try the real KDE cursor on the Brave demo

<details>
<summary><b>Show the experimental steps</b></summary>

This uses the real mouse and keyboard through KDE’s desktop portals. Text recognition runs locally. The test needs Pillow, NumPy, SciPy, Tesseract with English data and the installed Brave icon.

1. Open the [FormSmarts demo](https://formsmarts.com/registration-form-demo) in one Brave window at 100% zoom. Keep the address, the first five empty fields and the panel icon visible.
2. From the dashboard in another app, choose **Select Brave and fill**. Review the prompt and approve one monitor in KDE. If the form is already in front, use `./noca-linux-bridge kde-form --foreground-only` to skip the panel click.
3. Keep your hands off the keyboard and mouse. The bridge checks First Name, Last Name, Email, Address and City before attempting fictional entries. It never presses Submit. A website may receive edits as you type.

Use **Stop** or KDE’s sharing indicator to cancel. Review any partial input before trying again. Read the [focus and privacy limits](SECURITY.md) before testing.

</details>

<details>
<summary><b>Other commands I use</b></summary>

| Command | What it does |
| --- | --- |
| `noca-bridge --no-browser` | Starts the local server and prints the URL |
| `noca-bridge --port 0` | Asks Linux for a free port |
| `./noca-linux-bridge gui` | Opens the Qt 6 app |
| `./noca-linux-bridge doctor --json` | Prints a setup report for review |
| `./noca-linux-bridge connect --backend capture --once` | Reads one approved frame in memory and closes sharing |
| `./noca-linux-bridge test` | Runs the isolated X11 test |

</details>

## Project notes

- [How I install, test and update it](docs/START-HERE.md) · [Build packages](docs/DISTRIBUTION.md)
- [Test another desktop](docs/TESTING.md) · [Report a result](CONTRIBUTING.md) · [Work in progress](STATUS.md)
- [Security](SECURITY.md) · [Apache 2.0 license](LICENSE) · [Attribution](NOTICE)

I maintain this independently. The optional patch targets the [pinned upstream revision](UPSTREAM). I’m tracking [NVIDIA’s Wayland discussion](https://github.com/NVIDIA/NOCA/issues/81).
