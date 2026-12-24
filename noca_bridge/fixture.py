"""Render an ephemeral visual challenge. No images or entered text go to disk."""
import os
import secrets
import time


def main(wayland_vm=False):
    if not wayland_vm and (os.environ.get("BRIDGE_CHILD") != str(os.getppid()) or os.getenv("WAYLAND_DISPLAY")):
        raise SystemExit("Run the isolated test command.")
    print("imports", flush=True)
    from PySide6.QtWidgets import QApplication, QWidget, QPushButton, QLineEdit, QLabel
    from .harness import exercise
    app = QApplication([])
    connection = None
    dimensions = (960, 720)
    if wayland_vm:
        from PySide6.QtWidgets import QMessageBox
        from threading import Event
        from .portal import Portal
        from .engine import Session, Blocked
        if app.platformName() != "wayland" or len(app.screens()) != 1:
            raise Blocked("Use a single-output Wayland test VM.")
        if QMessageBox.question(None, "Isolated VM only",
                "Only continue in a disposable VM. Allow one click and typing noca "
                "in this full-screen test? Press Escape to stop.",
                QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel) != QMessageBox.Yes:
            raise Blocked("Test cancelled.")
        connection = Session(Portal(Event()))
        app.screenAdded.connect(lambda *_: connection.io.invalidate())
        app.screenRemoved.connect(lambda *_: connection.io.invalidate())
        screen = app.primaryScreen()
        for signal in (screen.geometryChanged, screen.orientationChanged, screen.logicalDotsPerInchChanged):
            signal.connect(lambda *_: connection.io.invalidate())
        dimensions = (screen.size().width(), screen.size().height())
        if (connection.io.display.size != dimensions or connection.io.display.origin != (0, 0)
                or screen.devicePixelRatio() != 1 or dimensions[0] < 960 or dimensions[1] < 720):
            connection.stop()
            raise Blocked("Set the VM to one monitor of at least 960 × 720 at 100% scale.")
    print("window", flush=True)
    window = QWidget()
    window.resize(*dimensions)
    from PySide6.QtGui import QShortcut, QKeySequence
    def cancel():
        if connection:
            connection.stop()
        window.close()
    shortcut = QShortcut(QKeySequence("Escape"), window)
    shortcut.activated.connect(cancel)
    window.setWindowTitle("NOCA • Isolated input test")
    count = QLabel("Clicks  0", window)
    count.setGeometry(310, 165, 340, 48)
    button = QPushButton("Click once", window)
    button.setGeometry(310, 250, 340, 80)
    field = QLineEdit(window)
    field.setGeometry(310, 370, 340, 56)
    label = QLabel("Waiting for the controller", window)
    label.setGeometry(310, 470, 340, 65)
    clicks = 0
    marker = secrets.token_bytes(8)
    tiles = [QWidget(window) for _ in marker]
    for i, tile in enumerate(tiles):
        tile.setGeometry(320 + i * 40, 203, 32, 24)

    def redraw():
        stage = 2 if field.text() == "noca" and clicks == 1 else clicks
        if clicks != 1 and (clicks or field.text()):
            stage = 3
        for i, tile in enumerate(tiles):
            tile.setStyleSheet(f"background-color: rgb({marker[i]}, {stage * 70}, 133)")
        count.setText(f"Clicks  {clicks}")
        if field.text() == "noca" and clicks == 1:
            label.setText("Verified")

    def clicked():
        nonlocal clicks
        clicks += 1
        field.setFocus()
        redraw()

    def pump():
        for _ in range(4):
            app.processEvents()
            time.sleep(0.015)

    def guard(kind):
        pump()
        if not window.isActiveWindow() or not window.isVisible():
            return False
        if kind == "active":
            return clicks == 0 and button.isEnabled() and not field.text()
        if kind == "editing":
            return clicks == 1 and field.hasFocus() and "noca".startswith(field.text())
        if kind == "click":
            return clicks == 0 and not field.text()
        return clicks == 1 and field.hasFocus() and not field.text()

    def check(frame, stage):
        pump()
        if frame.size != dimensions or clicks != min(stage, 1) or not window.isActiveWindow():
            return None
        if not all(max(abs(a - b) for a, b in zip(frame.getpixel((336 + i * 40, 215)),
                                                       (byte, stage * 70, 133))) <= 6
                   for i, byte in enumerate(marker)):
            return None
        if stage == 2 and (field.text() != "noca" or label.text() != "Verified"):
            return None
        print(("click", "typing", "verify")[stage], flush=True)
        return (480, 290)

    button.clicked.connect(clicked)
    field.textChanged.connect(redraw)
    redraw()
    window.showFullScreen()
    window.activateWindow()
    pump()
    window.windowHandle().requestActivate()
    pump()
    print("capture", flush=True)
    if connection:
        from PySide6.QtCore import QTimer
        pulse = QWidget(window)
        pulse.setGeometry(24, 24, 18, 18)
        pulse.show()
        timer = QTimer(window)
        timer.timeout.connect(lambda: pulse.setVisible(not pulse.isVisible()))
        timer.start(90)
        def tick():
            pump()
            return connection.io.video.read()
        connection.io.frame = tick
    try:
        print(exercise(check, guard, connection))
    finally:
        if connection:
            connection.stop()


if __name__ == "__main__":
    main()
