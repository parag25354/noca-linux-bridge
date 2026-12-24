"""Bindings for the pinned NOCA visual contract. Imported only by NOCA or tests."""
import io
import secrets
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Thread
from time import monotonic_ns

from computer_controller.platforms.linux import visual as linux
from computer_controller.contracts.adapters import AdapterCapabilities, AdapterMethod
from .engine import Blocked, Session

PROVIDER = "linux-portal"


class PortalAdapter(linux.LinuxVisualAdapter):
    """Retain NOCA's request validators, precondition checks and physical lease."""

    def __init__(self, bridge, scheduler=None, exercise=None):
        super().__init__(native=bridge.io, scheduler=scheduler, input_executor=exercise)
        self.bridge = bridge
        self.exercise = exercise
        self.seen = None
        self.generation = secrets.randbits(52) + 1
        self.monitor = f"portal-{self.generation}"

    @staticmethod
    def _require_context(context):
        if context.platform.value != "linux" or context.provider != PROVIDER:
            raise linux.LinuxVisualUnsupported("platform_or_provider")
        if context.absolute_deadline_monotonic_ns <= monotonic_ns():
            raise Blocked("Request expired.")

    def capabilities(self):
        methods = []
        details = {}
        if not self.bridge.stopped.is_set():
            if self.bridge.io.embedded:
                methods.extend((AdapterMethod.CAPTURE_VISUAL,
                                AdapterMethod.GET_SCREEN_GEOMETRY,
                                AdapterMethod.ENUMERATE_ROOTS))
                details["capture_backend"] = "pipewire"
            if self.exercise and self._scheduler and self.bridge.io.embedded:
                if self.bridge.io.mouse:
                    methods.append(AdapterMethod.DISPATCH_VISUAL_POINTER)
                    details["pointer_backend"] = "portal"
                if self.bridge.io.keyboard:
                    methods.append(AdapterMethod.DISPATCH_VISUAL_KEYBOARD)
                    details["keyboard_backend"] = "portal"
        return AdapterCapabilities(methods=methods, rounding_rule=linux.LINUX_ROUNDING,
                                   platform_details={"session": "wayland"}, **details)

    def _dispatch_values(self, operation, trace, error_category):
        values = super()._dispatch_values(operation, trace, error_category)
        values["path_name"] = f"linux-portal:{operation}"
        return values

    def _bounds(self, context, method):
        self._require_context(context)
        self._require_method(method)
        if self.bridge.shape is None:
            self.bridge.observe()
        self.bridge.check()
        self._require_context(context)
        width, height = self.bridge.shape
        return linux.IntRect(x=0, y=0, width=width, height=height)

    def get_screen_geometry(self, request):
        bounds = self._bounds(request.context, AdapterMethod.GET_SCREEN_GEOMETRY)
        size = self.bridge.io.display.size
        return linux.AdapterGeometryResult(screen=linux.ScreenGeometryData(
            virtual_screen_bounds_desktop_px=bounds,
            displays=[linux.DisplayGeometry(
                display_id=self.monitor, bounds_desktop_px=bounds,
                scale=bounds.width / size[0] if size else 1.0, primary=True)],
            coordinate_unit="desktop_px"))

    def enumerate_roots(self, request):
        rect = self._bounds(request.context, AdapterMethod.ENUMERATE_ROOTS)
        roots = []
        if isinstance(request.pid, linux.UnsetType):
            roots.append(linux.NativeRootDescriptor(
                provider=PROVIDER, provider_identity=self.monitor,
                native_surface_identity=self.monitor, kind=linux.RootKind.DISPLAY,
                bounds=linux.Rect(x=0, y=0, width=rect.width, height=rect.height),
                active=True, focused=False, transient=False,
                capabilities=[linux.RootCapability.VISUAL_OBSERVE]))
        return linux.AdapterEnumerateRootsResult(provider_generation=self.generation, roots=roots)

    def capture(self, request):
        self._require_context(request.context)
        self._require_method(AdapterMethod.CAPTURE_VISUAL)
        if not isinstance(request.root, linux.UnsetType):
            root = request.root
            if (root.descriptor.kind != linux.RootKind.DISPLAY or
                    root.provider_generation != self.generation or
                    root.native_surface_identity != self.monitor or
                    root.provider_identity != self.monitor):
                raise linux.LinuxVisualUnsupported("scope")
        if not isinstance(request.display_id, linux.UnsetType) and request.display_id != self.monitor:
            raise linux.LinuxVisualUnsupported("display")
        self.seen = None
        seen, frame = self.bridge.observe()
        w, h = frame.size
        output = io.BytesIO()
        frame.save(output, "PNG" if request.media_type == "image/png" else "JPEG")
        self._require_context(request.context)
        # The authorized monitor is the complete adapter desktop, in frame pixels.
        result = linux.AdapterCaptureResult(
            backend="pipewire", image_bytes=output.getvalue(), media_type=request.media_type,
            geometry=linux.VisualGeometry(
                image_width_px=w, image_height_px=h, display_id=self.monitor,
                capture_origin_desktop_px=linux.IntPoint(x=0, y=0),
                capture_bounds_desktop_px=linux.IntRect(x=0, y=0, width=w, height=h),
                display_scale=w / seen.display.size[0] if seen.display.size else 1.0,
                capture_to_desktop_transform=linux.AffineTransform(a=1, b=0, c=0, d=1, tx=0, ty=0),
                rounding_rule=linux.LINUX_ROUNDING),
            cursor=linux.CursorMetadata(system_cursor_included=True, composition_confirmed=True),
            captured_at=linux._timestamp())
        self.seen = seen
        return result

    def close(self):
        self.bridge.stop()


class CaptureWorker:
    """Serialize the GLib context even when the controller uses a thread pool."""
    def __init__(self):
        self.stop = Event()
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="bridge-portal")
        try:
            pending = self.pool.submit(self.connect)
            self.adapter = pending.result(timeout=105)
        except BaseException:
            self.stop.set()
            if not pending.cancel():
                # Teardown must execute on the connection owner, even after timeout.
                def finish():
                    if not pending.exception():
                        pending.result().close()
                self.pool.submit(finish)
            self.pool.shutdown(wait=False)
            raise

        self.monitor_worker = Thread(target=self.monitor, daemon=True, name="bridge-watch")
        self.monitor_worker.start()

    def monitor(self):
        while not self.stop.wait(0.5):
            try:
                self.pool.submit(self.adapter.bridge.check).result(timeout=5)
            except Exception:
                self.stop.set()
                self.pool.submit(self.adapter.close)
                return

    def connect(self):
        from .portal import Portal
        return PortalAdapter(Session(Portal(self.stop, capture_only=True)))

    def capabilities(self):
        return self.adapter.capabilities()

    def get_screen_geometry(self, request):
        return self.pool.submit(self.adapter.get_screen_geometry, request).result(timeout=6)

    def enumerate_roots(self, request):
        return self.pool.submit(self.adapter.enumerate_roots, request).result(timeout=6)

    def capture(self, request):
        return self.pool.submit(self.adapter.capture, request).result(timeout=6)

    def close(self):
        self.stop.set()
        self.monitor_worker.join(timeout=5.5)
        try:
            self.pool.submit(self.adapter.close).result(timeout=6)
        finally:
            self.pool.shutdown(wait=False, cancel_futures=True)


def approved_adapter():
    return CaptureWorker()
