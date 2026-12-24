"""The short launcher opens only the address that this process bound."""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from noca_bridge.__main__ import dashboard, main
from noca_bridge.web import LocalServer, serve


class LauncherTests(unittest.TestCase):
    def test_dashboard_defaults_and_headless(self):
        with patch("noca_bridge.web.serve") as run:
            for args, port, launch in [([],8765,True),(["--no-browser","--port","0"],0,False)]:
                with patch("sys.argv",["noca-bridge", *args]):
                    self.assertEqual(dashboard(),0)
                run.assert_called_with(port,launch=launch)
            self.assertEqual(main(["web"]),0)
            run.assert_called_with(8765,launch=False)

    def test_actual_loopback_port(self):
        from threading import Event
        opened = Event()
        def browser(url):
            self.assertEqual(url, f"http://{server.host}/")
            opened.set()
        def verify(server_instance, poll_interval):
            self.assertTrue(opened.wait(2))
        with LocalServer(0) as server, patch("noca_bridge.web.LocalServer", return_value=server), \
                patch.object(server,"serve_forever", side_effect=lambda **kw: verify(server, **kw)), \
                patch("noca_bridge.web.open_browser", side_effect=browser), \
                patch.object(server.board,"command"), redirect_stdout(StringIO()) as output:
            serve(0,launch=True)
            self.assertIn(server.host,output.getvalue())
