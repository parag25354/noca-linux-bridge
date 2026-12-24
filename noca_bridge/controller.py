"""Bindings for the pinned NOCA visual contract. Imported only by NOCA or tests."""
import io
from concurrent.futures import ThreadPoolExecutor
from threading import Event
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
                methods.append(AdapterMethod.CAPTURE_VISUAL)
                details["capture_backend"] = "pipewire"
            if self.exercise and self._scheduler:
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

    def capture(self, request):
        self._require_context(request.context)
        self._require_method(AdapterMethod.CAPTURE_VISUAL)
        if not isinstance(request.root, linux.UnsetType) or not isinstance(
            request.display_id, linux.UnsetType
        ):
            raise linux.LinuxVisualUnsupported("scope")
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
                image_width_px=w, image_height_px=h,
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
        self.pool = ThreadPoolExecutor(max_workers=1)
        try:
            self.adapter = self.pool.submit(self.connect).result(timeout=100)
        except BaseException:
            self.stop.set()
            self.pool.shutdown(wait=False, cancel_futures=True)
            raise

    def connect(self):
        from .portal import Portal
        return PortalAdapter(Session(Portal(self.stop, capture_only=True)))

    def capabilities(self):
        return self.adapter.capabilities()

    def capture(self, request):
        return self.pool.submit(self.adapter.capture, request).result(timeout=6)

    def close(self):
        self.stop.set()
        self.pool.submit(self.adapter.close).result(timeout=6)
        self.pool.shutdown()


def approved_adapter():
    return CaptureWorker()
