"""Desktop cursor exercise using synthetic RGB frames and a recording transport."""
from pathlib import Path
from threading import Event
from unittest import TestCase, skipUnless
from unittest.mock import patch
from importlib.util import find_spec

from PIL import Image, ImageDraw, ImageFont
from noca_bridge import kde_demo as demo
from noca_bridge.engine import Blocked, Display, Session

ICON = Path("/opt/brave.com/brave/product_logo_48.png")
FONT = Path("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf")
SAMPLES = ("mira", "vale", "demo72@example.com", "24 maple lane", "oakbay")


def mock_frame():
    img = Image.new("RGB", (1280, 900), "white")
    paint = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(FONT), 18)
    paint.text((150,53), "formsmarts.com/registration-form-demo",font=font,fill="black")
    for i,name in enumerate(("First Name","Last Name","Email","Address","City")):
        y=216+i*94
        paint.text((350,y),name,font=font,fill="black")
        paint.rectangle((350,y+28,700,y+64),outline="gray")
    icon=Image.open(ICON).convert("RGBA").resize((36,36))
    img.paste(icon,(626,855),icon)
    return img


class MockPortal:
    display = Display(7, (0,0), (1280,900))
    mouse = keyboard = True

    def __init__(self, image):
        self.image = image
        self.foreground = False
        self.events = []
        self.focus = -1
        self.text = [""] * 5
        self.open = True

    def valid(self):
        return self.open

    def close(self):
        self.open = False

    def frame(self):
        shot = self.image.copy()
        if not self.foreground and not any(event[0]=="button" for event in self.events):
            ImageDraw.Draw(shot).rectangle((0, 0, 1279, 170), fill="white")
        if self.focus >= 0 and not self.text[self.focus]:
            top = 244+94*self.focus
            ImageDraw.Draw(shot).line((359,top+6,359,top+30),fill="black")
        for idx, value in enumerate(self.text):
            if value:
                ImageDraw.Draw(shot).text((360, 250+idx*94),value,font=ImageFont.truetype(str(FONT),17),fill="black")
        return shot

    def send(self, action, *args):
        self.events.append((action, *args))
        if action == "move":
            self.position = args
        if action == "button" and args[1] == 0:
            x,y = self.position
            if y < 800:
                self.focus = round((y-262)/94)
        if action == "key" and args[1] == 1:
            self.text[self.focus] += chr(args[0])


class FakeStop(Event):
    def wait(self, delay):
        return self.is_set()


class KdeTest(TestCase):
    def test_fixed_text_allowlist(self):
        for _ in range(20):
            self.assertTrue(all(demo.valid_sample(v) for v in demo.values()))
        for v in ["", "mira\n", "home", "tab", "a@b.com", "submit", "mira\t", None, "demo72@example.com\r"]:
            self.assertFalse(demo.valid_sample(v))

    def test_refuse_missing_grant(self):
        io = MockPortal(None)
        io.keyboard = False
        with self.assertRaises(Blocked):
            demo.run(Session(io), Event(), lambda _:None)
        self.assertFalse(io.events)

    @skipUnless(ICON.exists() and FONT.exists() and find_spec("scipy"), "Requires KDE demo assets")
    def test_live_style_cursor_protocol(self):
        try:
            reader = demo.Reader()
        except Blocked:
            self.skipTest("English OCR missing")
        page = mock_frame()
        session = Session(MockPortal(page))
        with patch.object(demo,"values",return_value=SAMPLES):
            demo.run(session, FakeStop(), lambda _:None, lambda:reader)
        self.assertEqual(tuple(session.io.text), SAMPLES)
        events=session.io.events
        self.assertEqual(len([e for e in events if e == ("button",272,1)]), 6)
        self.assertEqual([e for e in events if e[0]=="move"][0][1:],(644.5,873.5))
        self.assertFalse(any(e[0]=="key" and e[1] in (13,9,65293) for e in events))

    @skipUnless(ICON.exists() and FONT.exists() and find_spec("scipy"), "Requires KDE demo assets")
    def test_nonempty_and_fake_domain_blocked(self):
        try:
            reader=demo.Reader()
        except Blocked:
            self.skipTest("English OCR missing")
        self.addCleanup(reader.close)
        frame=mock_frame()
        bar=demo.address(reader,frame)
        ImageDraw.Draw(frame).rectangle((415,254,445,263),fill="black")
        with self.assertRaises(Blocked):
            demo.fields(reader,frame,bar)
        ImageDraw.Draw(frame).rectangle((0,0,1279,138),fill="white")
        with self.assertRaises(Blocked):
            demo.address(reader,frame)

    def test_no_unverified_focus(self):
        from importlib.util import find_spec
        if not find_spec("numpy"):
            self.skipTest("NumPy unavailable")
        blank = Image.new("RGB",(200,110),"white")
        self.assertFalse(demo.focused_blank(blank,blank,(10,21,156,58)))

    @skipUnless(ICON.is_file() and FONT.is_file() and find_spec("scipy"), "Requires demo icon")
    def test_ambiguous_target_never_clicks(self):
        page = mock_frame()
        logo = Image.open(ICON).convert("RGBA").resize((28,28))
        page.paste(logo, (224,852), logo)
        with self.assertRaises(Blocked):
            demo.panel_icon(page)
        with self.assertRaises(Blocked):
            demo.panel_icon(Image.new("RGB",page.size,"black"))

    def test_cancellation_before_button_down(self):
        mock = MockPortal(Image.new("RGB", (1280,900),"white"))
        session = Session(mock)
        stop = Event()
        snap, _ = session.observe()
        def guard():
            if mock.events:
                stop.set()
                raise Blocked("Stopped")
        with self.assertRaises(Blocked):
            session.dispatch(snap,"click",(230,80),guard)
        self.assertEqual([e[0] for e in mock.events],["move"])
        self.assertFalse(mock.open)

    @skipUnless(ICON.exists() and FONT.exists() and find_spec("scipy"), "Requires KDE demo assets")
    def test_foreground_demo_does_not_minimize(self):
        try:
            reader = demo.Reader()
        except Blocked:
            self.skipTest("English OCR missing")
        io = MockPortal(mock_frame())
        io.foreground = True
        with patch.object(demo, "values", return_value=SAMPLES):
            demo.run(Session(io), FakeStop(), lambda _: None, lambda: reader)
        self.assertEqual(tuple(io.text), SAMPLES)
        self.assertEqual(io.events.count(("button", 272, 1)), 5)
        self.assertTrue(all(e[2] < 800 for e in io.events if e[0] == "move"))

    @skipUnless(ICON.exists() and FONT.exists() and find_spec("scipy"), "Requires KDE demo assets")
    def test_wrong_page_after_selection_never_types(self):
        try:
            reader = demo.Reader()
        except Blocked:
            self.skipTest("English OCR missing")
        page = mock_frame()
        ImageDraw.Draw(page).rectangle((0,0,1279,150),fill="white")
        io = MockPortal(page)
        with self.assertRaises(Blocked):
            demo.run(Session(io), FakeStop(), lambda _: None, lambda: reader)
        self.assertEqual(io.events.count(("button", 272, 1)), 1)
        self.assertFalse(any(event[0]=="key" for event in io.events))
