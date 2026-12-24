"""Actions shared by the GUI and CLI."""
from threading import Event
from .engine import Session, Blocked
from .doctor import diagnose


def inspect_session(stopped, mode, report, run_once=False):
    from .portal import Portal
    if mode == "x11":
        raise Blocked("Native X11 belongs to NOCA. Choose Test for a private X11 check.")
    io = Portal(stopped, capture_only=mode == "capture")
    connection = Session(io)
    try:
        seen, frame = connection.observe()
        w, h = frame.size
        del frame
        label = "Capture only" if not io.mouse and not io.keyboard else "Monitor shared"
        report(f"{label}  •  {w} × {h} pixels\n"
               f"Fresh frame received   /   Mouse grant {'yes' if io.mouse else 'no'}   /   "
               f"Keyboard grant {'yes' if io.keyboard else 'no'}\n"
               "This check sends no input. Stop to end sharing.")
        if run_once:
            return
        while not stopped.wait(0.25):
            connection.check()
    finally:
        connection.stop()


def run_test(kind):
    if kind == "private":
        from .isolated import isolated
        return isolated()
    if kind == "vm":
        from .fixture import main
        main(wayland_vm=True)
        return "Verified in the test VM."
    raise Blocked("Unknown test.")


def message(error):
    if isinstance(error, Blocked):
        return str(error)
    if isinstance(error, ImportError):
        return "A Python dependency is missing. Check Setup and the installation guide."
    if isinstance(error, TimeoutError):
        return "The test timed out. Stop and reconnect."
    return "The desktop request failed. Check sharing permissions, lock state and PipeWire."
