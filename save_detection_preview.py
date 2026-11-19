
import time
import cv2

from pathlib import Path
from capture_engine import CaptureEngine
from inference_engine import InferenceEngine

HWND = 2294928
DURATION = 30
OUTPUT = Path(__file__).resolve().parent / "geforce_detection_preview.png"

capture = CaptureEngine()
engine = InferenceEngine()

best_frame = None
best_detection = None
processed_frames = 0
last_sequence = 0

try:
    capture.start_capture(HWND)
    print("Capturing GeForce NOW for 30 seconds...")

    start = time.perf_counter()

    while time.perf_counter() - start < DURATION:
        result = capture.get_latest_frame()

        if result is None:
            time.sleep(0.002)
            continue

        frame, sequence = result

        if sequence == last_sequence:
            time.sleep(0.002)
            continue

        last_sequence = sequence
        processed_frames += 1

        detections = engine.infer(frame)

        for detection in detections:
            if (
                best_detection is None
                or detection["confidence"] > best_detection["confidence"]
            ):
                best_detection = detection.copy()
                best_frame = frame.copy()

    if best_frame is not None:
        x1 = int(best_detection["x1"])
        y1 = int(best_detection["y1"])
        x2 = int(best_detection["x2"])
        y2 = int(best_detection["y2"])

        cv2.rectangle(
            best_frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0, 255),
            3
        )

        label = (
            f'{best_detection["class_name"]} '
            f'{best_detection["confidence"]:.1%}'
        )

        cv2.putText(
            best_frame,
            label,
            (x1, max(y1 - 10, 30)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0, 255),
            2
        )

        cv2.imwrite(str(OUTPUT), best_frame)

        print("Best detection:", best_detection)
        print("Image saved:", OUTPUT)
    else:
        print("No detections during the test.")
        print("No detection preview was created.")

    print("Processed frames:", processed_frames)

finally:
    capture.stop_capture()
    print("Capture stopped.")
