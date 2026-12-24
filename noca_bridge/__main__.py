"""NOCA Linux Bridge CLI."""
import argparse
import json
import sys
from threading import Event
from . import __version__
from .actions import inspect_session, run_test, message
from .doctor import diagnose
from .engine import Blocked


def dashboard():
    """Open the local dashboard from the short console command."""
    return main(["web", *sys.argv[1:]], auto_open=True)


def main(argv=None, *, auto_open=False):
    parser = argparse.ArgumentParser(prog="noca-bridge" if auto_open else "noca-linux-bridge")
    parser.add_argument("--version", action="version", version=__version__)
    cmd = parser.add_subparsers(dest="action")
    cmd.add_parser("gui", help="open setup")
    doctor = cmd.add_parser("doctor", help="read capabilities without sharing")
    doctor.add_argument("--json", action="store_true")
    connect = cmd.add_parser("connect", help="ask the desktop to share one monitor")
    connect.add_argument("--backend", choices=["auto", "portal", "capture", "x11"], default="auto")
    connect.add_argument("--once", action="store_true", help="disconnect after one fresh frame")
    test = cmd.add_parser("test", help="run an isolated controller check")
    test.add_argument("--wayland-vm", action="store_true", help="interactive, disposable VM only")
    web = cmd.add_parser("web", help="run the private browser dashboard on localhost")
    web.add_argument("--port", type=int, default=8765, help="loopback TCP port (0 selects a free port)")
    kde = cmd.add_parser("kde-form", help="use the real KDE pointer and five fictional entries in the Brave FormSmarts demo")
    kde.add_argument("--foreground-only",action="store_true",help="never click the taskbar, require the demo already in front")
    web.add_argument("--browser", action=argparse.BooleanOptionalAction,
                     default=auto_open, help="open the dashboard in the default browser")
    args = parser.parse_args(argv)
    try:
        if args.action == "kde-form":
            from .kde_demo import run_interactive
            run_interactive(args.foreground_only)
        elif args.action == "web":
            from .web import serve
            serve(args.port, launch=args.browser)
        elif args.action == "doctor":
            data = diagnose()
            print(json.dumps(data, indent=2) if args.json else
                  "\n".join(f"{k.replace('_', ' ').capitalize():22} {v}" for k, v in data.items()))
        elif args.action == "connect":
            backend = diagnose()["backend"] if args.backend == "auto" else args.backend
            print("Select one monitor in the system dialog. Ctrl+C stops sharing.", flush=True)
            inspect_session(Event(), backend, lambda m: print(m, flush=True), args.once)
        elif args.action == "test":
            print(run_test("vm" if args.wayland_vm else "private"))
        else:
            from .gui import launch
            return launch()
        return 0
    except KeyboardInterrupt:
        print("Stopped.")
        return 130
    except Exception as exc:
        print(message(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
