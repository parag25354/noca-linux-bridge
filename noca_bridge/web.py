"""Loopback dashboard. The portal job owns its D-Bus and PipeWire resources."""
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path
import re
from threading import Event, Lock, Thread
import time

from . import __version__
from .actions import message, run_test
from .doctor import diagnose
from .engine import Blocked, Session

ASSETS = Path(__file__).with_name("web")
FILES = {"/": ("index.html", "text/html; charset=utf-8"),
         "/app.js": ("app.js", "text/javascript; charset=utf-8"),
         "/app.css": ("app.css", "text/css; charset=utf-8"),
         "/mark.svg": ("mark.svg", "image/svg+xml")}
SHARING = {"capture", "devices", "kde-form"}


def open_portal(stop, capture_only):
    from .portal import Portal
    return Portal(stop, capture_only=capture_only)


class Dashboard:
    """At most one grant, held by the tab that started it. Only predefined tests are available."""
    def __init__(self, probe=diagnose, portal=open_portal, private=run_test):
        self.probe = probe
        self.portal = portal
        self.private = private
        self.lock = Lock()
        self.finished = Event()
        self.finished.set()
        self.cancel = Event()
        self.owner = None
        self.job = None
        self.phase = "idle"
        self.result = ""
        self.report = {}
        self.frame = None
        self.serial = 0
        self.grants = {}
        self.events = deque(maxlen=50)
        self.since = None
        self.ping = 0
        self.last_test = None
        self.requested = False
        self.move_until = None
        self.record("Local server started", "info")

    def record(self, description, kind="info"):
        self.events.appendleft({"time": time.strftime("%H:%M:%S"), "label": description, "kind": kind})

    def status(self, client):
        with self.lock:
            own = self.owner == client and client is not None
            if own:
                self.ping = time.monotonic()
            return dict(version=__version__, setup=self.report, phase=self.phase,
                        result=self.result, job=self.job, owner=own,
                        elapsed=int(time.monotonic()-self.since) if self.since else 0,
                        sequence=self.serial if own and self.frame else 0,
                        grants=self.grants if own else {}, events=list(self.events),
                        lastTest=self.last_test, requested=self.requested)

    def preview(self, client):
        with self.lock:
            if self.owner == client and self.phase == "live" and time.monotonic() - self.ping < 12:
                return self.frame
            return None

    def clear(self):
        self.frame = None
        self.move_until = None
        self.grants = {}
        self.since = None

    def command(self, action, client):
        with self.lock:
            if action == "center":
                if (self.job != "devices" or self.owner != client or self.phase != "live"
                        or not self.grants.get("mouse") or self.move_until is not None
                        or time.monotonic() - self.ping > 2):
                    raise Blocked("Connect with a pointer grant and a fresh preview first.")
                self.move_until = time.monotonic() + 2
                return
            if action == "stop":
                if self.job not in SHARING:
                    raise Blocked("There is no active monitor session.")
                if self.owner != client:
                    raise Blocked("Stop sharing from the tab that connected or the system sharing indicator.")
                self.cancel.set()
                self.clear()
                self.phase = "stopping"
                return
            if self.job:
                raise Blocked("Wait for the current operation to finish.")
            if action not in {"check", "private", *SHARING}:
                raise Blocked("Unknown command.")
            if action in SHARING and self.report.get("session") != "wayland":
                raise Blocked("Screen sharing needs a Wayland desktop. Run Check setup again.")
            if action == "kde-form" and self.report.get("desktop") != "KDE":
                raise Blocked("This demo needs an interactive KDE Wayland session.")
            self.cancel = Event()
            self.finished.clear()
            self.clear()
            self.result = ""
            self.owner = client
            self.job = action
            self.ping = time.monotonic()
            self.phase = {"check": "checking", "private": "testing"}.get(action, "asking")
            if action in SHARING:
                self.requested = True
                self.record("Requested monitor sharing" if action == "capture" else
                            "Requested monitor and device permissions")
            if action == "private":
                self.record("Started the private X11 test")
            if action in SHARING:
                Thread(target=self.watch_tab, args=(self.cancel,), daemon=True, name="bridge-watch").start()
            Thread(target=self.run, args=(action,), daemon=True, name="bridge-action").start()

    def watch_tab(self, stop):
        # This also cancels a permission chooser that outlives the browser tab.
        while not stop.wait(0.5):
            with self.lock:
                if self.cancel is not stop or self.job not in SHARING:
                    return
                if time.monotonic() - self.ping > 12:
                    stop.set()
                    self.clear()
                    self.phase = "stopping"
                    self.record("Sharing ended because the tab disconnected")
                    return

    def run(self, action):
        phase = "idle"
        note = ""
        try:
            if action == "check":
                data = self.probe()
                with self.lock:
                    self.report = data
                note = "Setup checked"
            elif action == "kde-form":
                self.form_demo()
                phase = "passed"
                note = "Verified five fictional entries in the Brave demo. Sharing ended without submitting."
            elif action == "private":
                note = self.private("private")
                phase = "passed"
            else:
                self.share(action)
                note = "Screen sharing stopped"
        except Exception as exc:
            if self.cancel.is_set():
                note = "Screen sharing stopped"
            else:
                phase = "error"
                note = message(exc)
        finally:
            with self.lock:
                self.clear()
                self.cancel.set()
                self.job = self.owner = None
                self.result = note
                self.phase = phase
                if action == "private":
                    self.last_test = {"passed": phase == "passed", "message": note}
                self.record(note, "error" if phase == "error" else "ok")
                self.finished.set()

    def form_demo(self):
        from .kde_demo import run
        monitor = self.portal(self.cancel, False)
        session = Session(monitor)
        try:
            with self.lock:
                self.phase = "running"
                self.since = time.monotonic()
                self.grants = dict(mouse=monitor.mouse, keyboard=monitor.keyboard)
                self.record("Started a single KDE form check")

            def report(label):
                with self.lock:
                    self.record(label, "ok")
            run(session, self.cancel, report)
        finally:
            session.stop()

    def share(self, action):
        monitor = self.portal(self.cancel, action == "capture")
        session = Session(monitor)
        try:
            while not self.cancel.is_set():
                seen, image = session.observe()
                image.thumbnail((1280, 800))
                encoded = io.BytesIO()
                image.save(encoded, "JPEG", quality=78)
                del image
                session.check()
                with self.lock:
                    if self.cancel.is_set():
                        break
                    if self.since is None:
                        self.record("Received the first approved frame", "ok")
                        self.since = time.monotonic()
                    self.phase = "live"
                    self.frame = encoded.getvalue()
                    self.serial += 1
                    self.grants = dict(width=seen.pixels[0], height=seen.pixels[1],
                                       mouse=monitor.mouse, keyboard=monitor.keyboard)
                    deadline = self.move_until
                    self.move_until = None
                if deadline is not None:
                    def guard():
                        if self.cancel.is_set() or time.monotonic() > deadline:
                            raise Blocked("Movement expired. Start a fresh session.")
                    session.dispatch(seen, "center", None, guard)
                    with self.lock:
                        self.record("Sent one pointer move to the monitor center", "ok")
                    return
                self.cancel.wait(0.3)
        finally:
            with self.lock:
                self.clear()
            session.stop()

    def close(self):
        with self.lock:
            self.cancel.set()
            self.clear()
        self.finished.wait(8)


class Handler(BaseHTTPRequestHandler):
    # Never include path, headers, raw errors or request data in logs.
    def log_message(self, *_):
        pass

    def send_data(self, code, mime, body):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store, private")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; "
                         "style-src 'self'; img-src 'self' blob:; connect-src 'self'; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def reply(self, code, data):
        self.send_data(code, "application/json", json.dumps(data, allow_nan=False).encode())

    def local(self):
        return (self.headers.get_all("Host") == [self.server.host] and
                self.headers.get("Sec-Fetch-Site", "none") in {"same-origin", "none"})

    def do_GET(self):
        # A browser extension may launch a cross-site navigation. Only the
        # static shell is public. All session and preview calls remain POST.
        if self.headers.get_all("Host") != [self.server.host]:
            return self.reply(403, {})
        if self.path not in FILES:
            return self.reply(404, {})
        filename, mime = FILES[self.path]
        self.send_data(200, mime, (ASSETS / filename).read_bytes())

    def do_POST(self):
        client = self.headers.get("X-Bridge-Tab", "")
        if (not self.local() or self.headers.get_all("Origin") != ["http://" + self.server.host]
                or not re.fullmatch(r"[0-9a-f]{48}", client)
                or self.headers.get("Content-Type") != "application/json"
                or self.headers.get("Transfer-Encoding") or self.headers.get_all("Content-Length") != ["2"]
                or self.rfile.read(2) != b"{}"):
            return self.reply(403, {})
        cmd = self.path.removeprefix("/api/")
        if not self.path.startswith("/api/"):
            return self.reply(404, {})
        board = self.server.board
        if cmd == "status":
            return self.reply(200, board.status(client))
        if cmd == "frame":
            image = board.preview(client)
            if image is None:
                return self.reply(409, {"error": "No active frame for this tab."})
            return self.send_data(200, "image/jpeg", image)
        try:
            board.command(cmd, client)
        except Blocked as error:
            return self.reply(409, {"error": str(error)})
        self.reply(202, {"accepted": True})


class LocalServer(ThreadingHTTPServer):
    def __init__(self, port=8765, board=None):
        super().__init__(("127.0.0.1", port), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.board = board or Dashboard()

    def get_request(self):
        conn, address = super().get_request()
        conn.settimeout(4)
        return conn, address

    def handle_error(self, request, client_address):
        pass

    def server_close(self):
        self.board.close()
        super().server_close()


def open_browser(url):
    import webbrowser
    try:
        webbrowser.open_new_tab(url)
    except (OSError, webbrowser.Error):
        # The printed URL also works with no graphical browser installed.
        pass


def serve(port=8765, *, launch=False):
    if not 0 <= port <= 65535:
        raise Blocked("Choose a local port between 0 and 65535.")
    try:
        server = LocalServer(port)
    except OSError as exc:
        import errno
        if launch and port == 8765 and exc.errno == errno.EADDRINUSE:
            # Always open our own listener, never a different process on the default port.
            server = LocalServer(0)
        else:
            raise Blocked("Cannot bind the local server. Try --port 0 for a free port.") from None
    with server:
        server.board.command("check", None)
        print(f"Open http://{server.host}/   •   Ctrl+C to quit", flush=True)
        if launch:
            Thread(target=open_browser, args=(f"http://{server.host}/",),
                   daemon=True, name="bridge-browser").start()
        server.serve_forever(poll_interval=0.25)
