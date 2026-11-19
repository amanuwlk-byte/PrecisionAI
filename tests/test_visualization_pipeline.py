import threading
import time
import unittest
from copy import deepcopy
from unittest.mock import patch
from types import SimpleNamespace

import numpy as np

from capture_engine import CaptureEngine
from live_pipeline import LivePipeline
from visualization_data import build_visualization, capture_rect
from window_geometry import read_window_geometry


def geometry(x=100, y=200, width=640, height=480):
    return {"hwnd": 42, "coordinate_space": "desktop_physical_pixels",
            "window_rect": (x, y, x + width, y + height),
            "extended_frame_rect": (x, y, x + width, y + height),
            "client_rect": (x + 8, y + 30, x + width - 8, y + height - 8)}


class MappingTests(unittest.TestCase):
    def setUp(self):
        self.metadata = {"width": 640, "height": 480, "timestamp": 10.,
                         "window": geometry()}
        self.result = {"status": "ACTIVE", "frame_sequence": 7,
                       "inference_timestamp": 10.1, "error": None,
                       "detections": [{"x1": 10., "y1": 20., "x2": 30.,
                                       "y2": 40., "confidence": .9}]}

    def snapshot(self, current=None):
        return build_visualization(self.result, self.metadata,
                                   current or geometry(), now=10.2)

    def test_box_and_confidence(self):
        data = self.snapshot()
        self.assertTrue(data["mapping_available"])
        self.assertEqual(data["detections"][0]["desktop_box"],
                         {"x1": 110., "y1": 220., "x2": 130., "y2": 240.})
        self.assertEqual(data["detections"][0]["confidence"], .9)
        self.assertIsNone(data["detections"][0]["desktop_keypoints"])
        self.assertNotIn("keypoints", data["detections"][0])

    def test_window_movement_negative_monitor(self):
        data = self.snapshot(geometry(-900, -100))
        self.assertEqual(data["detections"][0]["desktop_box"]["x1"], -890.)
        self.assertEqual(data["detections"][0]["desktop_box"]["y1"], -80.)
        self.assertEqual(data["frame"]["window"], geometry())

    def test_resize_requires_matching_new_frame(self):
        resized = geometry(width=800, height=600)
        data = self.snapshot(resized)
        self.assertFalse(data["mapping_available"])
        self.assertNotIn("desktop_box", data["detections"][0])
        self.metadata.update(width=800, height=600, window=resized)
        self.assertTrue(self.snapshot(resized)["mapping_available"])

    def test_supplied_pose_only_and_snapshot_isolation(self):
        self.result["detections"][0].update(
            keypoints=[{"x": 4., "y": 8., "confidence": .7}],
            skeleton_edges=[])
        data = self.snapshot()
        self.assertEqual(data["detections"][0]["desktop_keypoints"],
                         [{"x": 104., "y": 208., "confidence": .7}])
        data["detections"][0]["keypoints"][0]["x"] = 999
        data["frame"]["window"]["hwnd"] = 99
        self.assertEqual(self.result["detections"][0]["keypoints"][0]["x"], 4.)
        self.assertEqual(self.metadata["window"]["hwnd"], 42)

    def test_stale_inactive_missing_and_wrong_window(self):
        self.assertFalse(build_visualization(self.result, None, None)["mapping_available"])
        self.assertEqual(build_visualization(self.result, self.metadata,
                         geometry(), now=11.)["detections"], [])
        for status in ("FOCUS LOST", "MINIMIZED", "CLOSED", "ERROR", "STOPPED"):
            self.result["status"] = status
            self.assertEqual(self.snapshot()["detections"], [])
        self.result["status"] = "ACTIVE"
        wrong = geometry()
        wrong["hwnd"] = 43
        self.assertFalse(self.snapshot(wrong)["mapping_available"])
        self.metadata["window"] = None
        self.assertFalse(self.snapshot()["mapping_available"])

    def test_client_region_and_ambiguity(self):
        window = geometry()
        self.assertEqual(capture_rect(window, 624, 442), window["client_rect"])
        window["client_rect"] = (0, 0, 640, 480)
        self.assertIsNone(capture_rect(window, 640, 480))


class FakeCapture:
    def __init__(self):
        self.status = "STOPPED"
        self.current = geometry()
        self.packet = None
        self.lock = threading.Lock()

    def start_capture(self, hwnd):
        self.status = "ACTIVE"

    def stop_capture(self):
        self.status = "STOPPED"

    def get_status(self):
        return self.status

    def get_window_geometry(self):
        return deepcopy(self.current)

    def get_latest_frame_packet(self):
        with self.lock:
            return self.packet

    def deliver(self, sequence, width=640, height=480):
        with self.lock:
            self.packet = {"frame": np.zeros((height, width, 4), np.uint8),
                           "sequence": sequence, "metadata": {
                               "width": width, "height": height,
                               "timestamp": time.perf_counter(),
                               "window": deepcopy(self.current)}}


class FakeInference:
    def __init__(self, **kwargs):
        self.calls = 0

    def infer(self, frame):
        self.calls += 1
        return [{"x1": 1., "y1": 2., "x2": 3., "y2": 4., "confidence": .8}]


class PipelineTests(unittest.TestCase):
    def wait_for(self, predicate):
        deadline = time.perf_counter() + 2
        while time.perf_counter() < deadline:
            if predicate():
                return
            time.sleep(.005)
        self.fail("Pipeline did not deliver within two seconds")

    def test_headless_delivery_move_resize_focus_and_stop(self):
        with patch("live_pipeline.CaptureEngine", FakeCapture), patch(
                "live_pipeline.InferenceEngine", FakeInference):
            pipeline = LivePipeline()
        pipeline.start(42)
        try:
            pipeline.capture.deliver(1)
            self.wait_for(lambda: pipeline.get_latest_result()["processed_frames"] == 1)
            data = pipeline.get_visualization_data()
            self.assertTrue(data["mapping_available"])
            self.assertEqual(data["frame_sequence"], 1)
            self.assertEqual(data["frame"]["width"], 640)
            self.assertLessEqual(data["frame"]["timestamp"], data["inference_timestamp"])
            time.sleep(.02)
            self.assertEqual(pipeline.inference.calls, 1)
            pipeline.capture.current = geometry(-100, 50)
            self.assertEqual(pipeline.get_visualization_data()["detections"][0]
                             ["desktop_box"]["x1"], -99.)
            pipeline.capture.current = geometry(width=800, height=600)
            self.assertFalse(pipeline.get_visualization_data()["mapping_available"])
            pipeline.capture.deliver(2, 800, 600)
            self.wait_for(lambda: pipeline.get_latest_result()["frame_sequence"] == 2)
            self.assertTrue(pipeline.get_visualization_data()["mapping_available"])
            pipeline.capture.status = "FOCUS LOST"
            self.assertEqual(pipeline.get_visualization_data()["detections"], [])
            self.wait_for(lambda: pipeline.get_status() == "FOCUS LOST")
            pipeline.capture.status = "ACTIVE"
            self.wait_for(lambda: pipeline.get_status() == "ACTIVE")
        finally:
            pipeline.stop()
        self.assertEqual(pipeline.get_visualization_data()["detections"], [])
        self.assertIsNone(pipeline.get_visualization_data()["frame"])

    def test_capture_packet_legacy_api_and_copy(self):
        engine = CaptureEngine()
        engine._latest_frame = np.zeros((10, 20, 4), np.uint8)
        engine._frame_sequence = 5
        engine._frame_metadata = {"width": 20, "window": geometry()}
        with patch.object(engine, "get_status", return_value="ACTIVE"):
            packet = engine.get_latest_frame_packet()
            self.assertIs(packet["frame"], engine.get_latest_frame()[0])
            self.assertEqual(packet["sequence"], 5)
            packet["metadata"]["window"]["hwnd"] = 99
            self.assertEqual(engine._frame_metadata["window"]["hwnd"], 42)
        with patch.object(engine, "get_status", return_value="CLOSED"):
            self.assertIsNone(engine.get_latest_frame_packet())

    def test_real_geometry_invalid_handle(self):
        self.assertIsNone(read_window_geometry(0))

    def test_native_callback_metadata_and_lifetime(self):
        class Control:
            def stop(self):
                pass

            def wait(self):
                pass

        class NativeCapture:
            def __init__(self, **kwargs):
                self.options = kwargs

            def event(self, handler):
                setattr(self, handler.__name__, handler)
                return handler

            def start_free_threaded(self):
                return Control()

        engine = CaptureEngine()
        image = np.ones((480, 640, 4), np.uint8)
        with patch("capture_engine.WindowsCapture", NativeCapture), patch(
                "capture_engine.win32gui.IsWindow", return_value=True), patch.object(
                engine, "_window_status", return_value="ACTIVE"), patch.object(
                engine, "get_window_geometry", return_value=geometry()):
            engine.start_capture(42)
            native = engine._capture
            native.on_frame_arrived(SimpleNamespace(frame_buffer=image, timespan=123), None)
            packet = engine.get_latest_frame_packet()
            self.assertEqual(packet["metadata"]["source_timestamp"], 123)
            self.assertEqual(packet["metadata"]["width"], 640)
            self.assertEqual(packet["metadata"]["height"], 480)
            self.assertEqual(packet["metadata"]["timestamp"], engine.get_frame_timestamp())
            self.assertEqual(native.options["window_hwnd"], 42)
            self.assertFalse(packet["frame"].flags.writeable)
            image[:] = 0
            self.assertEqual(packet["frame"][0, 0, 0], 1)
            native.on_closed()
            self.assertIsNone(engine.get_latest_frame_packet())
            engine.stop_capture()


if __name__ == "__main__":
    unittest.main()
