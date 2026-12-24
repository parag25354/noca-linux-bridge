"""Exercise the actual NOCA Linux visual adapter in an isolated desktop."""
import io
import json
import time
from PIL import Image
from computer_controller.contracts import adapters as a, execution as e
from computer_controller.contracts.testing.builders import build_adapter_context
from computer_controller.core.physical_input import PhysicalInputAuthority, PhysicalInputAcquire
from computer_controller.platforms.linux import visual as linux
from .controller import PortalAdapter, PROVIDER
from .engine import Blocked


class Lease:
    def __init__(self, provider):
        self.authority = PhysicalInputAuthority()
        end = time.monotonic_ns() + 25_000_000_000
        self.session = self.authority.acquire(PhysicalInputAcquire(
            contract_version=1, owner_id="bridge-test", desktop_resource_key="private-test",
            lease_id="lease_bridge_test", absolute_deadline_monotonic_ns=end))
        self.context = build_adapter_context(physical=True).model_copy(update={
            "provider": provider, "absolute_deadline_monotonic_ns": end,
            "physical_input_token_id": self.session.token.token_id,
            "lease_id": "lease_bridge_test"})

    def physical_session(self, token, lease):
        if token != self.session.token.token_id or lease != self.context.lease_id:
            raise Blocked("Input lease mismatch.")
        self.session.checkpoint()
        return self.session


class FixtureInput:
    """Single-purpose executor, absent from the public controller factory."""
    def __init__(self, bridge, guard):
        self.bridge = bridge
        self.guard = guard
        self.adapter = None
        self.target = None

    def emit(self, lease, trace, kind, value):
        if not self.guard(kind):
            raise Blocked("Fixture lost focus or moved.")
        if kind == "click" and value != self.target:
            raise Blocked("The target has changed.")
        with lease.native_dispatch():
            trace.begin("portal")
            def checkpoint():
                lease.checkpoint()
                if not self.guard("active" if kind == "click" else "editing"):
                    raise Blocked("The test window changed during dispatch.")
            self.bridge.dispatch(self.adapter.seen, kind, value, checkpoint)
            trace.record_attempt(kind, True)
            trace.system_pointer_moved = kind == "click"
            trace.complete()

    def dispatch_pointer(self, lease, request, trace):
        point = request.end_desktop_px
        if request.operation.value != "click" or request.click_count != 1 or request.button.value != "left":
            raise Blocked("Only a single test click is allowed.")
        self.emit(lease, trace, "click", (point.x, point.y))

    def dispatch_keyboard(self, lease, request, trace):
        if request.operation.value != "type_text" or request.text != "noca":
            raise Blocked("Only the fixture phrase is allowed.")
        self.emit(lease, trace, "text", request.text)


def exercise(check, guard, bridge=None):
    from computer_controller.platforms.linux.x11 import X11VisualNative
    lease = Lease(PROVIDER if bridge else linux.LINUX_PROVIDER)
    adapter = None
    try:
        if bridge:
            executor = FixtureInput(bridge, guard)
            adapter = PortalAdapter(bridge, lease, executor)
            executor.adapter = adapter
        else:
            adapter = linux.LinuxVisualAdapter(native=X11VisualNative(), scheduler=lease)

        def observe(stage):
            # Only observations may be polled. No click or text retry.
            for _ in range(15):
                snap = adapter.capture(a.AdapterCaptureRequest(
                    context=lease.context, media_type="image/png", include_system_cursor=True))
                with Image.open(io.BytesIO(snap.image_bytes)) as frame:
                    point = check(frame.convert("RGB"), stage)
                    if point is not None:
                        return point
                time.sleep(0.06)
            raise Blocked("Fresh screenshot did not verify the test window.")

        root = "root_bridge_test"

        def validated(model, **values):
            return model.model_validate_json(json.dumps(values))

        def passed(kind):
            return validated(e.PreconditionCheck, kind=kind, phase="under_input_lock", required=True,
                                       status="passed", safe_details={"focus_root_id": root})

        x, y = observe(0)
        if bridge:
            executor.target = (x, y)
        if not guard("click"):
            raise Blocked("Button unavailable.")
        result = adapter.dispatch_pointer(validated(a.AdapterPointerRequest,
            context=lease.context.model_dump(mode="json", exclude_unset=True), operation="click", end_desktop_px=dict(x=x, y=y),
            button="left", click_count=1, interval_ms=0, preconditions=[passed("hit_test").model_dump(mode="json", exclude_unset=True)]))
        if result.provider_accepted is not True:
            raise Blocked("Click unconfirmed. Test stopped.")
        observe(1)
        if not guard("text"):
            raise Blocked("Text field lost focus.")
        result = adapter.dispatch_keyboard(validated(a.AdapterKeyboardRequest,
            context=lease.context.model_dump(mode="json", exclude_unset=True), operation="type_text", text="noca", interval_ms=10,
            expected_focus_root_id=root, preconditions=[passed("focus_owner").model_dump(mode="json", exclude_unset=True)]))
        if result.provider_accepted is not True:
            raise Blocked("Typing unconfirmed. Test stopped.")
        observe(2)
        return "Passed • Three NOCA captures verified one click and the phrase noca."
    finally:
        lease.authority.release(lease.session)
        if adapter:
            adapter.close()
