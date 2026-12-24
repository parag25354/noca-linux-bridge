# noca-linux-bridge

I built this because I wanted to try NVIDIA NOCA on my Fedora KDE desktop
without switching out of Wayland. I wanted to see what worked and try a
click and some typing without letting an agent loose on my main desktop.

I used ChatGPT and LM Studio with Qwen and several other models to help me
build and debug this. I tested the controller on a private X11 display.
I'm still testing the Wayland side.

## Start with a private copy

**Experimental.** I verified the isolated X11 click and typing test. On
Fedora KDE Wayland, the bridge received a shared frame and clicked the Brave
panel icon. The live test stopped at the address check before typing. The
full Wayland agent workflow is still open.

1. [Set up a private GitHub copy and install the bridge](docs/START-HERE.md).
2. Run `./noca-linux-bridge doctor` on your desktop. It needs no API key.
3. Run `./noca-linux-bridge web` and open [Desktop control](http://127.0.0.1:8765/).
4. Start with **Screen only**, approve a monitor and press **Stop**.
   Run the [private click and typing test](docs/INSTALL.md#controller-test)
   before considering any real desktop input.

[Security](SECURITY.md) · [Test results](docs/MATRIX.md) · [Contribution rules](CONTRIBUTING.md) · [Project status](STATUS.md)

## Browser dashboard

Run `./noca-linux-bridge web` from the source folder and open
[Desktop control](http://127.0.0.1:8765/). The server runs in your desktop
session. Keep that terminal open. Choose `web --port 0` for a free port.

- **Check setup** reads your desktop and portal capabilities.
- **Screen only** asks KDE to share one monitor when you press **Connect**.
  The preview stays in the connecting tab. Select a different monitor from
  the dashboard if you have one, to avoid showing the page inside itself.
- **Screen + devices** checks the grants KDE returns for mouse and keyboard.
  Connect checks grants. The separate KDE demo can use real input after approval.
- **Stop** clears the preview and ends the grant. **Reconnect** opens a new
  chooser. Refreshing the page or closing the tab ends its preview.
- **Run test** launches the one-click and typing proof on an isolated Xvfb
  desktop. It needs the [controller setup](docs/INSTALL.md#controller-test).
- **Diagnostics** shows the available features. **Activity** lists the
  50 most recent results in memory. Press Ctrl+C in the terminal to quit.

## Start here

1. Download the source ZIP and extract it. Open a terminal in the extracted folder.
2. Run `./noca-linux-bridge doctor`. It reads capabilities without opening a sharing dialog.
3. Run `./noca-linux-bridge gui`. If Qt is missing, follow the
   [install guide](docs/INSTALL.md). The native packages add an application menu entry.
4. On Wayland choose **Approved monitor · frame only** and **Test**.
   Select one monitor in the system dialog. Look for the frame dimensions.
   **Stop** ends sharing. **Reconnect** asks again and lets you switch monitors.
5. To see which input devices the desktop grants, choose **Automatic** and **Connect**.
   This asks for shared-screen and remote-device access. It sends zero input.
   Mouse and keyboard grants appear separately. If asked, approve only what you want to test.

For a click and typing check, choose **Private X11 window**. It needs Xvfb
and the separate pinned NOCA Python controller. The disposable display has a
random challenge, a button, a counter and a text field. Three captures verify
the target, the single click and the final phrase. [Set up the fixture](docs/INSTALL.md#controller-test).

| Command | Purpose |
| --- | --- |
| `./noca-linux-bridge doctor --json` | Shareable setup report |
| `./noca-linux-bridge connect --backend capture --once` | Read one approved monitor frame into memory and close |
| `./noca-linux-bridge connect --backend portal` | Inspect combined grants until Ctrl+C |
| `./noca-linux-bridge test` | Private Xvfb proof through NOCA |
| `./noca-linux-bridge --version` | Installed bridge version |

The GUI and CLI use the same Python code. Each process owns its own consent.
The system chooser selects a single monitor. Apps cannot transfer the grant.
A frame check is separate from a controller test, which is separate from
running an autonomous agent. See [verified results](docs/MATRIX.md).

## For developers

- [Installation, source integration and rollback](docs/INSTALL.md)
- [Wayland VM test and recovery](docs/TESTING.md)
- [Architecture and backend interface](docs/ARCHITECTURE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md) · [Security](SECURITY.md)
- [Contributing](CONTRIBUTING.md) · [Status](STATUS.md) · [NVIDIA draft](docs/UPSTREAM-PR.md)

See [agent prerequisites](docs/NOCA.md) and [package decisions](docs/DISTRIBUTION.md).

Independent Apache-2.0 project. NVIDIA names belong to their owners.
The patch targets the revision in [UPSTREAM](UPSTREAM).
See [NVIDIA/NOCA](https://github.com/NVIDIA/NOCA) and
[Wayland issue 81](https://github.com/NVIDIA/NOCA/issues/81).

## Local builds

The source includes [native build recipes](docs/DISTRIBUTION.md). Earlier 0.1.0 packages predate the browser and KDE updates. Use the current source for those features.
Check the matching entry in SHA256SUMS before installation.
See [package formats and Discover](docs/DISTRIBUTION.md) and
[NOCA deployment requirements](docs/NOCA.md).


## Try the real KDE cursor on the Brave demo

I added a separate **Select Brave and fill** button for a single KDE test.
This uses the desktop portals and local text recognition. Brave's extension
and Gemini are outside the input path.

1. Open https://formsmarts.com/registration-form-demo in Brave. Leave that
   tab selected. Keep the address visible and the first five fields blank
   and on screen. Use a single Brave window, 100% zoom and a visible panel.
2. Open the dashboard in another app. Choose **Select Brave and fill**,
   review the prompt and share one monitor with the pointer and keyboard.
   The terminal equivalent is `./noca-linux-bridge kde-form`. If Brave is
   already in front, add `--foreground-only` to forbid taskbar clicks.
3. Keep hands off the keyboard and mouse. The real pointer moves to Brave,
   clicks its panel icon, then targets First Name, Last Name, Email, Address
   and City. The bridge checks each fictional value visually. No Submit,
   payment, clipboard, AI call or screen file is involved. Use **Stop** or
   KDE's sharing indicator to cancel. Inspect any partial attempt before retrying.

The visual matcher needs Pillow, SciPy, NumPy, Tesseract with English data
and the installed Brave icon. It expects the stock icon on an outside
panel and clearly outlined, aligned inputs. A browser field can send edits
to the website while you type. Only use the test on the intended demo.
