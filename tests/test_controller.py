import unittest
from PIL import Image
from noca_bridge.engine import Session, Blocked
from test_engine import Fake


class Contract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import computer_controller
        except ModuleNotFoundError:
            raise unittest.SkipTest("Provide pinned NOCA controllers on PYTHONPATH")

    def test_controller_contract(self):
        from noca_bridge.harness import exercise
        io = Fake()
        io.pixels = (96, 54)
        io.frame = lambda: Image.new("RGB", io.pixels, (len(io.events), 0, 0))
        def check(frame, stage):
            self.assertEqual(frame.getpixel((0, 0))[0], (0, 3, 11)[stage])
            return (15, 16)
        exercise(check, lambda _: True, Session(io))
        self.assertEqual([x[0] for x in io.events], ["move", "button", "button"] + ["key"] * 8)

    def test_scope_restricted(self):
        from noca_bridge.controller import PortalAdapter
        from computer_controller.contracts.adapters import AdapterMethod
        adapter = PortalAdapter(Session(Fake()))
        self.assertEqual(set(adapter.capabilities().methods),
                         {AdapterMethod.CAPTURE_VISUAL, AdapterMethod.GET_SCREEN_GEOMETRY,
                          AdapterMethod.ENUMERATE_ROOTS})
        adapter.close()
        self.assertFalse(adapter.capabilities().methods)

    def test_focus_change(self):
        from noca_bridge.harness import exercise
        io = Fake()
        io.frame = lambda: Image.new("RGB", (96, 54))
        with self.assertRaises(Blocked):
            exercise(lambda *_: (12, 13), lambda k: k in ("click", "active"), Session(io))
        self.assertEqual(len(io.events), 3)

    def test_approved_monitor_and_stale_display(self):
        from noca_bridge.controller import PortalAdapter, PROVIDER
        from noca_bridge.harness import Lease
        from computer_controller.contracts import adapters as a
        from computer_controller.platforms.linux.visual import LinuxVisualUnsupported
        io = Fake()
        io.frame = lambda: Image.new("RGB", (96, 54))
        adapter = PortalAdapter(Session(io))
        lease = Lease(PROVIDER)
        try:
            ctx = lease.context
            roots = adapter.enumerate_roots(a.AdapterEnumerateRootsRequest(
                context=ctx, include_transient=False)).roots
            self.assertEqual(len(roots), 1)
            screen = adapter.get_screen_geometry(a.AdapterGeometryRequest(context=ctx)).screen
            self.assertEqual(screen.displays[0].display_id, roots[0].provider_identity)
            with self.assertRaises(LinuxVisualUnsupported):
                adapter.capture(a.AdapterCaptureRequest(context=ctx, display_id="stale",
                                                        media_type="image/png", include_system_cursor=True))
        finally:
            adapter.close()
            lease.authority.release(lease.session)
