"""Exercise combined consent, denied requests and fd ownership with fake services."""
from threading import Event
import unittest
from unittest.mock import patch, Mock
from types import SimpleNamespace
import os
from noca_bridge.portal import Portal, SC, RD, V
from noca_bridge.engine import Blocked
from gi.repository import Gio


class Consent(unittest.TestCase):
    def connect(self, devices=3, allowed=3, cancel=None):
        self.calls = []
        self.bus = Mock()
        path = "/org/freedesktop/portal/desktop/session/private/b1"
        self.bus.get_unique_name.return_value = ":1.88"
        self.bus.is_closed.return_value = False
        self.bus.call_with_unix_fd_list_sync.return_value = (V("(h)", (0,)), Mock())
        signals = {}

        def subscribe(owner, interface, signal, obj, arg, flags, callback):
            signals[signal] = callback
            return len(signals)

        self.bus.signal_subscribe.side_effect = subscribe
        self.signals = signals

        def call(bus, obj, interface, method, args, *_):
            self.calls.append((interface, method))
            if method == "Close":
                return V("()", ())
            opts = args.unpack()[-1]
            handle = "/org/freedesktop/portal/desktop/request/1_88/" + opts["handle_token"]
            result = {}
            if method == "CreateSession":
                result = {"session_handle": V("s", path)}
            if method == "Start":
                result = {"devices": V("u", allowed),
                          "streams": V("a(ua{sv})", [(42, {
                              "source_type": V("u", 1), "position": V("(ii)", (-120, 70)),
                              "size": V("(ii)", (1280, 720))})])}
            signals["Response"](self.bus, bus, handle, interface, "Response",
                                V("(ua{sv})", (int(method == cancel), result)))
            return V("(o)", (handle,))

        self.bus.call_sync.side_effect = call
        with patch.dict(os.environ, XDG_SESSION_TYPE="wayland"), patch(
                "noca_bridge.portal.portal_properties", return_value={
                    SC: {"AvailableSourceTypes": 1, "AvailableCursorModes": 2},
                    RD: {"AvailableDeviceTypes": devices}}), patch(
                "noca_bridge.portal.Gio.dbus_address_get_for_bus_sync", return_value="unix:path=/private"), patch(
                "noca_bridge.portal.Gio.DBusConnection.new_for_address_sync", return_value=self.bus), patch(
                "noca_bridge.portal.Portal.watch_lock", lambda obj: setattr(obj, "guards", [lambda: False])), patch(
                "noca_bridge.stream.Video") as video:
            video.return_value.healthy.return_value = True
            return Portal(Event())

    def test_combined(self):
        p = self.connect(3, 1)
        try:
            self.assertTrue(p.keyboard)
            self.assertFalse(p.mouse)
            self.assertTrue(p.valid())
            self.assertEqual(self.calls, [(RD, "CreateSession"), (RD, "SelectDevices"),
                                          (SC, "SelectSources"), (RD, "Start")])
            self.signals["Closed"]()
            self.assertFalse(p.valid())
        finally:
            p.close()
        self.assertEqual(self.calls[-1][1], "Close")

    def test_capture_only(self):
        p = self.connect(0)
        try:
            self.assertFalse(p.keyboard or p.mouse)
            self.assertEqual(self.calls, [(SC, "CreateSession"), (SC, "SelectSources"), (SC, "Start")])
        finally:
            p.close()

    def test_no_retry_after_denial(self):
        for step in ("CreateSession", "SelectDevices", "SelectSources", "Start"):
            with self.assertRaises(Blocked):
                self.connect(cancel=step)
            self.assertEqual(sum(method == step for _, method in self.calls), 1)
            self.bus.call_with_unix_fd_list_sync.assert_not_called()
            self.bus.close_sync.assert_called_once()
