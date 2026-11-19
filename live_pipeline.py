
import threading
import time
from copy import deepcopy

from capture_engine import CaptureEngine
from inference_engine import InferenceEngine
from visualization_data import build_visualization


class LivePipeline:
    """
    Connects window capture to real-time YOLO inference.

    Capture:
        Windows Graphics Capture

    Inference:
        ONNX Runtime with DirectML preference

    Processing:
        Latest-frame polling, inference, and detection storage.
    """

    def __init__(
        self,
        model_path=None,
        confidence_threshold=0.25,
        iou_threshold=0.45,
        poll_interval=0.002
    ):
        self.capture = CaptureEngine()

        self.inference = InferenceEngine(
            model_path=model_path,
            confidence_threshold=confidence_threshold,
            iou_threshold=iou_threshold
        )

        self.poll_interval = poll_interval

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._worker = None

        self._status = "STOPPED"
        self._error = None

        self._latest_detections = []
        self._latest_sequence = 0
        self._inference_ms = 0.0
        self._inference_timestamp = None
        self._processed_frames = 0
        self._frame_metadata = None

    @staticmethod
    def list_windows():
        """Return available application windows."""

        return CaptureEngine.list_windows()

    @property
    def active_providers(self):
        """Return ONNX Runtime execution providers."""

        return self.inference.active_providers

    def start(self, hwnd):
        """Start capture and the inference worker."""

        if self._worker is not None and self._worker.is_alive():
            raise RuntimeError("Live pipeline is already running.")

        self._stop_event.clear()

        with self._lock:
            self._status = "STARTING"
            self._error = None
            self._latest_detections = []
            self._latest_sequence = 0
            self._inference_ms = 0.0
            self._inference_timestamp = None
            self._processed_frames = 0
            self._frame_metadata = None

        try:
            self.capture.start_capture(hwnd)

            self._worker = threading.Thread(
                target=self._processing_loop,
                name="PrecisionAI-Inference",
                daemon=True
            )

            self._worker.start()

        except Exception as exc:
            self.capture.stop_capture()

            with self._lock:
                self._status = "ERROR"
                self._error = str(exc)

            raise

    def _processing_loop(self):
        """Process only new frames from the capture engine."""

        last_sequence = 0

        with self._lock:
            self._status = self.capture.get_status()

        while not self._stop_event.is_set():

            capture_status = self.capture.get_status()
            with self._lock:
                self._status = capture_status

            if capture_status != "ACTIVE":

                with self._lock:
                    self._status = capture_status
                    self._latest_detections = []

                time.sleep(self.poll_interval)
                continue

            latest = self.capture.get_latest_frame_packet()

            if latest is None:
                time.sleep(self.poll_interval)
                continue

            frame, sequence = latest["frame"], latest["sequence"]

            # Do not process the same frame twice.
            if sequence == last_sequence:
                time.sleep(self.poll_interval)
                continue

            last_sequence = sequence

            started = time.perf_counter()

            try:
                detections = self.inference.infer(frame)

            except Exception as exc:
                with self._lock:
                    self._status = "ERROR"
                    self._error = str(exc)
                    self._latest_detections = []

                self._stop_event.set()
                break

            finished = time.perf_counter()

            inference_ms = (finished - started) * 1000.0

            with self._lock:
                self._status = self.capture.get_status()

                if self._status == "ACTIVE":
                    self._latest_detections = detections
                else:
                    self._latest_detections = []

                self._latest_sequence = sequence
                self._inference_ms = inference_ms
                self._inference_timestamp = finished
                self._processed_frames += 1
                self._frame_metadata = latest["metadata"]

    def get_visualization_data(self, max_age_seconds=0.5):
        """Poll without a UI/event loop; no frame pixels are copied to consumers.

        The original get_latest_result() interface remains unchanged. Consumers
        must check mapping_available before drawing any desktop coordinates.
        """
        with self._lock:
            result = deepcopy(self._get_latest_result_unlocked())
            metadata = deepcopy(self._frame_metadata)
        geometry = self.capture.get_window_geometry()
        # Check focus synchronously too, rather than waiting for the worker poll.
        if result["status"] != "ERROR":
            result["status"] = self.capture.get_status()
        return build_visualization(result, metadata, geometry, max_age_seconds)

    def get_latest_result(self):
        """
        Return the latest pipeline result.

        Includes status, detections, frame sequence,
        inference duration, and processed-frame count.
        """

        with self._lock:
            return deepcopy(self._get_latest_result_unlocked())

    def _get_latest_result_unlocked(self):
        """Internal snapshot construction; caller must hold self._lock."""
        return {
            "status": self._status,
            "detections": self._latest_detections,
            "frame_sequence": self._latest_sequence,
            "inference_ms": self._inference_ms,
            "inference_timestamp": self._inference_timestamp,
            "processed_frames": self._processed_frames,
            "error": self._error
        }

    def get_status(self):
        """Return the current pipeline status."""

        with self._lock:
            return self._status

    def stop(self):
        """Stop inference processing and release capture resources."""

        self._stop_event.set()

        worker = self._worker

        if worker is not None and worker.is_alive():
            worker.join()

        self.capture.stop_capture()

        with self._lock:
            self._status = "STOPPED"
            self._latest_detections = []
            self._frame_metadata = None

        self._worker = None
