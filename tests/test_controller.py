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
        self.assertEqual(adapter.capabilities().methods, [AdapterMethod.CAPTURE_VISUAL])
        adapter.close()
        self.assertFalse(adapter.capabilities().methods)

    def test_focus_change(self):
        from noca_bridge.harness import exercise
        io = Fake()
        io.frame = lambda: Image.new("RGB", (96, 54))
        with self.assertRaises(Blocked):
            exercise(lambda *_: (12, 13), lambda k: k in ("click", "active"), Session(io))
        self.assertEqual(len(io.events), 3)
