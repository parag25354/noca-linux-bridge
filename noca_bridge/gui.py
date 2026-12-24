"""Qt 6 setup. Long-running requests own one worker and a cancel flag."""
import json
from threading import Event
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QApplication, QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QPlainTextEdit, QMainWindow, QCheckBox,
)
from .actions import inspect_session, run_test, message
from .doctor import diagnose


class Job(QThread):
    notice = Signal(str)
    report = Signal(dict)

    def __init__(self, kind, mode, parent):
        super().__init__(parent)
        self.kind = kind
        self.mode = mode
        self.stop = Event()

    def run(self):
        try:
            if self.kind == "check":
                self.report.emit(diagnose())
            elif self.kind == "share":
                inspect_session(self.stop, self.mode, self.notice.emit)
            else:
                self.notice.emit(run_test("private"))
        except Exception as error:
            self.notice.emit(message(error))


class Setup(QMainWindow):
    def __init__(self):
        super().__init__()
        self.job = None
        self.report = {}
        self.pending = False
        self.closing = False
        self.setWindowTitle("NOCA Linux Bridge")
        self.resize(720, 590)
        content = QWidget()
        self.setCentralWidget(content)
        column = QVBoxLayout(content)
        column.setContentsMargins(30, 26, 30, 24)
        column.setSpacing(15)

        def row(parent=column):
            layout = QHBoxLayout()
            layout.setSpacing(10)
            parent.addLayout(layout)
            return layout

        def button(layout, title, callback):
            b = QPushButton(title)
            b.setMinimumHeight(36)
            b.clicked.connect(callback)
            layout.addWidget(b)
            return b

        top = row()
        heading = QLabel("Desktop access")
        heading.setStyleSheet("font-size: 26px; font-weight: 650")
        top.addWidget(heading, 1)
        self.theme = QComboBox()
        self.theme.addItems(["System", "Light", "Dark"])
        self.theme.setAccessibleName("Theme")
        self.theme.currentIndexChanged.connect(self.colors)
        top.addWidget(self.theme)
        self.desktop = QLabel("Reading session properties…")
        column.addWidget(self.desktop)
        settings = row()
        settings.addWidget(QLabel("Backend"))
        self.mode = QComboBox()
        self.mode.addItems(["Automatic", "Wayland · combined portal", "Wayland · capture only", "Native X11"])
        settings.addWidget(self.mode, 1)
        self.check = button(settings, "Check Setup", lambda: self.start("check"))
        self.state = QLabel("Checking setup…")
        self.state.setMinimumHeight(102)
        self.state.setWordWrap(True)
        self.state.setTextFormat(Qt.PlainText)
        self.state.setFrameShape(QFrame.StyledPanel)
        self.state.setMargin(14)
        self.state.setStyleSheet("font-size: 15px; background: rgba(86,157,181,0.10); border-radius: 8px")
        column.addWidget(self.state)
        controls = row()
        self.connect_btn = button(controls, "Connect", lambda: self.start("share"))
        self.connect_btn.setDefault(True)
        self.reconnect = button(controls, "Reconnect", self.restart)
        self.stop = button(controls, "Stop", self.cancel)
        self.stop.setShortcut("Esc")
        tip = QLabel("Choose one monitor in the desktop dialog. Reconnect to change monitors.")
        tip.setWordWrap(True)
        column.addWidget(tip)
        tests = row()
        self.choice = QComboBox()
        self.choice.addItems(["Private X11 window • click and type", "Approved monitor • frame only"])
        tests.addWidget(self.choice, 1)
        self.test = button(tests, "Test", self.run_selected)
        info = row()
        info.addWidget(QLabel("<b>Setup details</b>"), 1)
        self.copy = button(info, "Copy Diagnostics", self.copy_report)
        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setMinimumHeight(116)
        column.addWidget(self.details, 1)
        self.start("check")

    def colors(self, index):
        scheme = [Qt.ColorScheme.Unknown, Qt.ColorScheme.Light, Qt.ColorScheme.Dark][index]
        QApplication.styleHints().setColorScheme(scheme)

    def copy_report(self):
        QApplication.clipboard().setText(json.dumps(self.report, indent=2))
        self.statusBar().showMessage("Setup details copied", 2500)

    def show_report(self, data):
        self.report = data
        self.desktop.setText(f"{data['distro'].title()}   /   {data['desktop']}   /   "
                             f"{data['session'].title()}   •   Recommended backend  {data['backend']}")
        self.state.setText(data["next"])
        self.details.setPlainText("\n".join(f"{key.replace('_', ' ').capitalize()}    {value}"
                                             for key, value in data.items() if key != "next"))

    def run_selected(self):
        self.start("private" if self.choice.currentIndex() == 0 else "share", frame_only=True)

    def start(self, kind, frame_only=False):
        if self.job:
            return
        mode = [self.report.get("backend", "none"), "portal", "capture", "x11"][self.mode.currentIndex()]
        if frame_only and kind == "share":
            mode = "capture"
        self.state.setText({"share": "Choose one monitor in the permission dialog.",
                            "check": "Checking setup…", "private": "Running on a private X11 display…"}[kind])
        self.job = Job(kind, mode, self)
        self.job.notice.connect(self.state.setText)
        self.job.report.connect(self.show_report)
        self.job.finished.connect(self.finished)
        for widget in (self.check, self.test, self.mode, self.choice, self.connect_btn):
            widget.setEnabled(False)
        self.stop.setEnabled(kind == "share")
        self.reconnect.setEnabled(kind == "share")
        self.job.start()

    def finished(self):
        stopped = self.job.stop.is_set()
        self.job.deleteLater()
        self.job = None
        self.stop.setEnabled(False)
        for widget in (self.check, self.test, self.mode, self.choice, self.connect_btn, self.reconnect):
            widget.setEnabled(True)
        if stopped:
            self.state.setText("Stopped. Reconnect to choose a monitor.")
        if self.closing:
            self.close()
        elif self.pending:
            self.pending = False
            self.start("share")

    def cancel(self):
        if self.job:
            self.job.stop.set()
            self.state.setText("Stopping…")

    def restart(self):
        if self.job:
            self.pending = True
            self.cancel()
        else:
            self.start("share")

    def closeEvent(self, event):
        if self.job:
            self.closing = True
            self.cancel()
            event.ignore()
        else:
            event.accept()


def launch():
    app = QApplication([])
    app.setDesktopFileName("io.github.noca_linux_bridge.Bridge")
    window = Setup()
    window.show()
    return app.exec()
