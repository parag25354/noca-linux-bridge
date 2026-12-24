"""Only run on a patched disposable checkout. Inject an approved fake session."""
import os
import asyncio
from types import SimpleNamespace
from unittest.mock import patch

from computer_controller.core.lifespan import lifespan
from computer_controller.core.physical_input import resolve_desktop_resource_key
from noca_bridge.controller import PortalAdapter
from noca_bridge.engine import Session
from test_engine import Fake


async def check():
    app = SimpleNamespace(state=SimpleNamespace())
    io = Fake()
    env = {"WAYLAND_DISPLAY": "wayland-private", "NOCA_LINUX_BRIDGE": "portal",
           "XDG_SESSION_TYPE": "wayland"}
    os.environ.pop("DISPLAY", None)
    with patch.dict(os.environ, env), patch("noca_bridge.controller.approved_adapter",
                                          return_value=PortalAdapter(Session(io))) as factory:
        assert resolve_desktop_resource_key().startswith("desktop:wayland")
        async with lifespan(app):
            factory.assert_called_once()
            assert isinstance(app.state.visual_adapter, PortalAdapter)
            assert "capture_visual" in [m.value for m in app.state.visual_adapter.capabilities().methods]
            assert not app.state.health_service.ready().ready
    assert not io.healthy
    print("Patched lifespan, pure Wayland resource key, restricted readiness and shutdown passed.")


if __name__ == "__main__":
    asyncio.run(check())
