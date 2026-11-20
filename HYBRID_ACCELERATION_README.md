# Precision AI — standalone hybrid tracking module

Python standard library only. No backend, ONNX runtime, capture API, or game access required.

## Run tests

```powershell
py -m unittest discover -s . -p "test_*.py" -v
```

## Example

```python
from hybrid_acceleration import Detection, HybridTracker
tracker = HybridTracker(prediction_ms=16)
# For each inference frame, convert YOLO xyxy detections to Detection objects.
results = tracker.update([Detection(100, 120, 160, 220, 0.9)], timestamp=1.0)
print(results[0].predicted_center)
```

The module associates same-class boxes across frames, smooths position, estimates velocity, and predicts a configurable number of milliseconds ahead. It does **not** accelerate YOLO inference itself, and performance/accuracy improvements have not been benchmarked against the user's application. It intentionally does not generate inputs.
