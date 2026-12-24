"""Browser integration contract with a synthetic display. No hardware requests."""
from http.client import HTTPConnection
import json
import threading
import time
import unittest
from unittest.mock import Mock
from PIL import Image

from noca_bridge.engine import Display, Blocked
from noca_bridge.web import LocalServer, Dashboard


class Monitor:
    display = Display(91, (-1280, 0), (1280, 720))
    mouse = keyboard = False

    def __init__(self):
        self.open = True

    def frame(self):
        return Image.new("RGB", (96, 54), "teal")

    def valid(self):
        return self.open

    def close(self):
        self.open = False


class BrowserControls(unittest.TestCase):
    def setUp(self):
        self.io = Monitor()
        self.transport = Mock(return_value=self.io)
        self.test = Mock(return_value="Passed")
        self.dash = Dashboard(lambda: {"session": "wayland"}, self.transport, self.test)
        self.server = LocalServer(0, self.dash)
        self.origin = "http://" + self.server.host
        self.thread = threading.Thread(target=self.server.serve_forever, args=(0.04,), daemon=True)
        self.thread.start()
        self.addCleanup(self.cleanup)
        self.client = "a"*48
        self.other = "b"*48
        self.assertEqual(self.call("check")[0], 202)
        self.assertTrue(self.dash.finished.wait(2))

    def cleanup(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(2)

    def call(self, command, client=None, origin=None, **extra):
        headers = {"Origin": origin or self.origin, "Content-Type": "application/json",
                   "X-Bridge-Tab": client or self.client, **extra}
        conn = HTTPConnection(self.server.host, timeout=3)
        try:
            conn.request("POST", "/api/"+command, b"{}", headers)
            response = conn.getresponse()
            self.assertIn("no-store", response.getheader("Cache-Control"))
            raw = response.read()
            if response.getheader("Content-Type") == "image/jpeg":
                return response.status, raw
            return response.status, json.loads(raw)
        finally:
            conn.close()

    def test_no_implicit_grant_or_input(self):
        self.call("status")
        self.assertEqual(self.call("frame")[0], 409)
        self.assertEqual(self.call("click")[0], 409)
        self.assertEqual(self.call("text")[0], 409)
        self.transport.assert_not_called()
        self.test.assert_not_called()

    def test_local_requests_only(self):
        self.assertEqual(self.call("capture", origin="https://other.invalid")[0], 403)
        self.assertEqual(self.call("capture", Host="other.invalid")[0], 403)
        self.assertEqual(self.call("capture", client="short")[0], 403)
        self.assertEqual(self.call("capture", **{"Sec-Fetch-Site": "cross-site"})[0], 403)
        self.transport.assert_not_called()

    def start(self):
        self.assertEqual(self.call("capture")[0], 202)
        for _ in range(50):
            result = self.call("status")[1]
            if result["phase"] == "live":
                return result
            time.sleep(0.02)
        self.fail(result["result"])

    def test_grant_and_cleanup(self):
        info = self.start()
        self.assertEqual(info["grants"]["width"], 96)
        self.assertEqual(self.transport.call_args.args[1], True)
        self.assertEqual(self.call("private")[0], 409)
        self.assertEqual(self.call("devices")[0], 409)
        self.assertEqual(self.call("frame", self.other)[0], 409)
        self.assertEqual(self.call("stop", self.other)[0], 409)
        self.assertTrue(self.call("frame")[1].startswith(b"\xff\xd8"))
        self.assertEqual(self.call("stop")[0], 202)
        self.assertTrue(self.dash.finished.wait(2))
        self.assertFalse(self.io.open)
        self.assertEqual(self.call("frame")[0], 409)

    def test_private_test_does_not_open_portal(self):
        self.assertEqual(self.call("private")[0], 202)
        self.assertTrue(self.dash.finished.wait(2))
        self.test.assert_called_once_with("private")
        self.transport.assert_not_called()
        self.assertTrue(self.call("status")[1]["lastTest"]["passed"])

    def test_expired_tab_closes_grant(self):
        self.start()
        with self.dash.lock:
            self.dash.ping = time.monotonic() - 15
        self.assertTrue(self.dash.finished.wait(3))
        self.assertFalse(self.io.open)
        self.assertIsNone(self.dash.preview(self.client))

    def test_error_redaction(self):
        self.transport.side_effect = ValueError("secret string")
        self.call("devices")
        self.assertTrue(self.dash.finished.wait(2))
        status = self.call("status")[1]
        self.assertEqual(status["phase"], "error")
        self.assertNotIn("secret string", str(status))
        self.transport.assert_called_once()

    def test_one_move_only_after_grant_and_confirmation(self):
        self.assertEqual(self.call("center")[0], 409)
        self.io.mouse = True
        actions = []
        self.io.send = lambda kind, *args: actions.append((kind, *args))
        self.assertEqual(self.call("devices")[0], 202)
        for _ in range(60):
            if self.call("status")[1]["phase"] == "live":
                break
            time.sleep(.02)
        self.assertEqual(self.call("center", self.other)[0], 409)
        self.assertEqual(self.call("center")[0], 202)
        self.assertEqual(self.call("center")[0], 409)
        self.assertTrue(self.dash.finished.wait(3))
        self.assertEqual([e[0] for e in actions], ["move"])
        self.assertFalse(self.io.open)

    def test_kde_form_requires_kde_and_a_new_grant(self):
        self.assertEqual(self.call("kde-form")[0], 409)
        self.transport.assert_not_called()
        self.dash.report["desktop"] = "KDE"
        self.assertEqual(self.call("kde-form")[0], 202)
        self.assertTrue(self.dash.finished.wait(2))
        self.assertFalse(self.io.open)
        self.assertEqual(self.call("status")[1]["phase"], "error")
        self.assertIsNone(self.dash.preview(self.client))
