"""Launch only a new, cookie-protected virtual X server. Never reuse DISPLAY."""
import os
from pathlib import Path
import select
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
from .engine import Blocked


def authority(path, number, cookie):
    fields = [socket.gethostname().encode(), number, b"MIT-MAGIC-COOKIE-1", cookie]
    path.write_bytes(struct.pack(">H", 256) +
                     b"".join(struct.pack(">H", len(x)) + x for x in fields))


def isolated():
    binary = shutil.which("Xvfb")
    if not binary:
        raise Blocked("Install Xvfb and the controller test dependencies first.")
    with tempfile.TemporaryDirectory(prefix="bridge-") as temp:
        auth = Path(temp) / "Xauthority"
        cookie = os.urandom(16)
        authority(auth, b"0", cookie)
        reader, writer = os.pipe()
        env = {k: os.environ[k] for k in ("PATH", "PYTHONPATH", "LANG", "LD_LIBRARY_PATH")
               if k in os.environ}
        env.update(HOME=temp, XDG_RUNTIME_DIR=temp, XAUTHORITY=str(auth),
                   XDG_SESSION_TYPE="x11", QT_QPA_PLATFORM="xcb", NO_AT_BRIDGE="1",
                   PYTHONDONTWRITEBYTECODE="1", QT_SCALE_FACTOR="1")
        try:
            server = subprocess.Popen([binary, "-displayfd", str(writer), "-auth", str(auth),
                                       "-nolisten", "tcp", "-screen", "0", "960x720x24", "-noreset"],
                                      env=env, pass_fds=(writer,), stderr=subprocess.DEVNULL)
        finally:
            os.close(writer)
        try:
            if not select.select([reader], [], [], 6)[0]:
                raise Blocked("Private display timed out.")
            number = os.read(reader, 32).strip()
            if not number.isdigit() or server.poll() is not None:
                raise Blocked("Private display failed to start.")
            authority(auth, number, cookie)
            env.update(DISPLAY=":" + number.decode(), BRIDGE_CHILD=str(os.getpid()))
            proc = subprocess.run([sys.executable, "-m", "noca_bridge.fixture"], env=env,
                                  capture_output=True, timeout=35)
            if proc.returncode:
                # Only the fixed stage identifier may leave the disposable desktop.
                stage = proc.stdout.decode(errors="ignore").splitlines()[-1:]
                detail = stage[0] if stage and stage[0] in (
                    "imports", "window", "capture", "click", "focus", "typing", "verify") else "startup"
                raise Blocked(f"Private test stopped at {detail}. Check Qt, Xvfb and NOCA dependencies.")
            return "Passed • Private X11 desktop, one click and verified text through NOCA."
        finally:
            os.close(reader)
            server.terminate()
            try:
                server.wait(3)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
