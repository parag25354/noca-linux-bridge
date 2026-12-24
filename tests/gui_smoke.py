"""Start Qt offscreen without any sharing requests."""
import os
os.environ["QT_QPA_PLATFORM"] = "offscreen"
from noca_bridge.gui import QApplication, Setup, QTimer

app = QApplication([])
window = Setup()
window.show()
for i in range(3):
    window.theme.setCurrentIndex(i)


def verify():
    if window.job is not None:
        QTimer.singleShot(40, verify)
        return
    window.copy_report()
    app.exit(0 if window.report and window.connect_btn.isEnabled()
             and "permission" in app.clipboard().text() else 1)


QTimer.singleShot(100, verify)
QTimer.singleShot(7500, lambda: app.exit(2))
raise SystemExit(app.exec())
