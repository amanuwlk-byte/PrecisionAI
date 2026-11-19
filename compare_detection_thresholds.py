
import time
import cv2

from pathlib import Path
from capture_engine import CaptureEngine
from inference_engine import InferenceEngine

OUTPUT_DIR = Path(__file__).resolve().parent
DURATION = 30

capture = CaptureEngine()
low_engine = InferenceEngine(confidence_threshold=0.10)

best_frame = None
best_detections = []
best_score = (-1, -1.0)
processed_frames = 0
last_sequence = 0


def annotate(frame, detections, filename, threshold):
    image = frame.copy()

    for detection in detections:
        x1 = int(detection["x1"])
        y1 = int(detection["y1"])
        x2 = int(detection["x2"])
        y2 = int(detection["y2"])

        cv2.rectangle(
            image, (x1, y1), (x2, y2),
            (0, 255, 0, 255), 3
        )

        label = (
            f'{detection["class_name"]} '
            f'{detection["confidence"]:.1%}'
        )

        cv2.putText(
            image, label,
            (x1, max(y1 - 10, 30)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (0, 255, 0, 255), 2
        )

    path = OUTPUT_DIR / filename
    cv2.imwrite(str(path), image)
    print("Saved:", path)


try:
    windows = CaptureEngine.list_windows()

    matches = [
        window for window in windows
        if "GeForce NOW" in window["title"]
    ]

    if not matches:
        raise RuntimeError(
            "GeForce NOW window not found. Open Fortnite first."
        )

    hwnd = matches[0]["hwnd"]
    print("Selected window:", matches[0]["title"])
    print("HWND:", hwnd)

    capture.start_capture(hwnd)

    print("30-second capture started. Keep Fortnite focused.")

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

        detections = low_engine.infer(frame)

        max_confidence = max(
            (d["confidence"] for d in detections),
            default=0.0
        )

        score = (len(detections), max_confidence)

        if score > best_score:
            best_score = score
            best_frame = frame.copy()
            best_detections = detections

    if best_frame is None:
        raise RuntimeError("No gameplay frame was captured.")

finally:
    capture.stop_capture()

print("\nCapture complete.")
print("Processed frames:", processed_frames)

# Re-run the exact same selected frame at 25%.
baseline_engine = InferenceEngine(confidence_threshold=0.25)
baseline_detections = baseline_engine.infer(best_frame)

print("\n===== 25% CONFIDENCE =====")
print("Detection count:", len(baseline_detections))

for detection in baseline_detections:
    print(detection)

print("\n===== 10% CONFIDENCE =====")
print("Detection count:", len(best_detections))

for detection in best_detections:
    print(detection)

cv2.imwrite(
    str(OUTPUT_DIR / "threshold_test_original.png"),
    best_frame
)

annotate(
    best_frame,
    baseline_detections,
    "threshold_test_025.png",
    0.25
)

annotate(
    best_frame,
    best_detections,
    "threshold_test_010.png",
    0.10
)

print("\nComparison finished.")
