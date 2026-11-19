
import threading
import time

import numpy as np
import win32gui

from windows_capture import WindowsCapture
from window_geometry import read_window_geometry
from copy import deepcopy


class CaptureEngine:
    """
    Precision AI window capture engine.

    - Enumerates visible application windows.
    - Captures a selected window using its HWND.
    - Maintains a one-frame latest-image buffer.
    - Rejects frames while the selected window is inactive.
    - Detects focus loss, minimization and window closure.
    """

    def __init__(self):
        self._lock = threading.Lock()

        self._capture = None
        self._control = None
        self._hwnd = None

        self._latest_frame = None
        self._frame_sequence = 0
        self._last_frame_time = None
        self._frame_metadata = None

        self._running = False
        self._closed = False

    @staticmethod
    def list_windows():
        """Return visible application windows and their HWNDs."""

        windows = []

        def enumerate_window(hwnd, _):
            if not win32gui.IsWindowVisible(hwnd):
                return

            title = win32gui.GetWindowText(hwnd).strip()

            if title:
                windows.append({
                    "hwnd": hwnd,
                    "title": title
                })

        win32gui.EnumWindows(enumerate_window, None)

        return windows

    def _window_status(self):
        """Determine the selected window's current state."""

        hwnd = self._hwnd

        if hwnd is None:
            return "NOT STARTED"

        if not win32gui.IsWindow(hwnd):
            return "CLOSED"

        if win32gui.IsIconic(hwnd):
            return "MINIMIZED"

        if win32gui.GetForegroundWindow() != hwnd:
            return "FOCUS LOST"

        return "ACTIVE"

    def get_status(self):
        """Return the current capture/window status."""

        if self._closed:
            return "CLOSED"

        if not self._running:
            return "STOPPED"

        return self._window_status()

    def start_capture(self, hwnd):
        """Start capturing the selected window."""

        if not win32gui.IsWindow(hwnd):
            raise ValueError("Invalid or unavailable window handle.")

        self.stop_capture()

        self._hwnd = int(hwnd)
        self._closed = False

        with self._lock:
            self._latest_frame = None
            self._frame_sequence = 0
            self._last_frame_time = None
            self._frame_metadata = None

        capture = WindowsCapture(
            cursor_capture=False,
            draw_border=False,
            window_hwnd=self._hwnd
        )

        @capture.event
        def on_frame_arrived(frame, capture_control):

            if self._window_status() != "ACTIVE":
                return

            # Copy the frame so it survives the native callback.
            image = frame.frame_buffer.copy()

            # Keep only the newest available frame.
            image.setflags(write=False)
            received = time.perf_counter()
            geometry = self.get_window_geometry()

            with self._lock:
                self._latest_frame = image
                self._frame_sequence += 1
                self._last_frame_time = received
                self._frame_metadata = {
                    "width": image.shape[1], "height": image.shape[0],
                    "timestamp": received, "source_timestamp": frame.timespan,
                    "source_timestamp_units": "100ns", "window": geometry,
                    "backend": "windows_graphics_capture"}

        @capture.event
        def on_closed():

            self._closed = True

            with self._lock:
                self._latest_frame = None
                self._frame_metadata = None

        self._capture = capture
        self._running = True

        try:
            self._control = capture.start_free_threaded()
        except Exception:
            self._running = False
            self._capture = None
            raise

    def get_latest_frame(self):
        """
        Return the newest active frame.

        Returns:
            (image, sequence_number) or None.

        Image format: BGRA, uint8, shape (height, width, 4).
        """

        if self.get_status() != "ACTIVE":
            return None

        with self._lock:
            if self._latest_frame is None:
                return None

            return (
                self._latest_frame,
                self._frame_sequence
            )

    def get_frame_timestamp(self):
        """Return the time the latest frame was received."""

        with self._lock:
            return self._last_frame_time

    def get_window_geometry(self):
        """Current selected-window bounds in physical desktop pixels."""
        hwnd = self._hwnd
        return read_window_geometry(hwnd) if hwnd is not None else None

    def get_latest_frame_packet(self):
        """Atomically pair the existing read-only frame with its own metadata."""
        if self.get_status() != "ACTIVE":
            return None
        with self._lock:
            if self._latest_frame is None:
                return None
            return {"frame": self._latest_frame, "sequence": self._frame_sequence,
                    "metadata": deepcopy(self._frame_metadata)}

    def stop_capture(self):
        """Stop capture and release its resources."""

        self._running = False

        control = self._control

        if control is not None:
            control.stop()
            control.wait()

        self._control = None
        self._capture = None

        with self._lock:
            self._latest_frame = None
            self._frame_metadata = None

        self._hwnd = None
        self._closed = False
