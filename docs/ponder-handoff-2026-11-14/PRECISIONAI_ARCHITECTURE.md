# PrecisionAI architecture

Snapshot: November 14, 2026. Root: `C:\Users\amanu\PrecisionAI`.
Source-confirmed unless explicitly labeled otherwise.

## Component graph

```text
Selected HWND
  -> WindowsCapture native callback
  -> CaptureEngine: immutable latest BGRA image + sequence + metadata
       -> window_geometry.read_window_geometry(HWND)
  -> LivePipeline background worker
       -> InferenceEngine.infer(image)
          -> RGB / letterbox / normalized tensor
          -> ONNX Runtime DirectML preferred, CPU fallback
          -> decode / clipping / confidence filter / NMS
       -> latest detection result + matching frame metadata
  -> LivePipeline.get_visualization_data()
       -> current window geometry + status
       -> visualization_data.build_visualization()
       -> consumer-owned frame/desktop detection snapshot
  -> future renderer (not implemented)

InputManager -> SendInputBackend or ViGEmBackend
[separate; no detection-to-input application integration]
```

## Production modules and connection points

| Module | Main interface | Imports from project |
|---|---|---|
| capture_engine.py | CaptureEngine.list_windows/start_capture/get_latest_frame/get_latest_frame_packet/get_frame_timestamp/get_window_geometry/get_status/stop_capture | window_geometry.read_window_geometry |
| inference_engine.py | InferenceEngine.preprocess/infer/decode/_nms; active_providers | Default models/PHIAI_100K.onnx |
| live_pipeline.py | LivePipeline.start/stop/get_latest_result/get_visualization_data/get_status | CaptureEngine, InferenceEngine, build_visualization |
| window_geometry.py | read_window_geometry(hwnd) | None |
| visualization_data.py | capture_rect(), build_visualization() | None |
| input_manager.py | InputManager and backend operations | None |

All paths are directly under the root except the model. No unified application
entry point exists. Tests instantiate LivePipeline with fake backends; standalone
experiments use capture/inference directly. No UI event loop is needed by the
production capture/inference worker, but the host process must remain alive.

## Frame and concurrency contract

Native capture runs free-threaded. The callback checks target-window activity,
copies the native BGRA uint8 image, marks it read-only, and publishes only the
latest image under a lock. Frames may be dropped intentionally rather than queued.

get_latest_frame() retains its original (image, sequence) contract.
get_latest_frame_packet() atomically supplies frame, sequence, and copied metadata:
width, height, monotonic receipt timestamp, native source timestamp (100ns),
backend name, and capture-time window geometry. The clocks are distinct.

The inference worker ignores repeated sequence numbers, calls infer(), and stores
detections and the SAME packet metadata. Consumers receive deep-copied result data.
get_latest_result() remains available with processing duration/count/status/errors.

## Detection and visualization contracts

Detection dictionaries contain class_id, class_name, confidence, x1/y1/x2/y2,
width, height in original capture pixels. Model-space coordinates are restored
before returning detections.

get_visualization_data(max_age_seconds=0.5) returns schema version 1, status,
error, sequence, frame metadata, current geometry, inference timestamp, freshness,
mapping_available, mapping_reason, and detections. It does not return image pixels.

Geometry uses physical desktop pixels. Rectangles are left/top/right/bottom and
can be negative for monitors left/above the primary. Windows outer, DWM extended,
and client rectangles are reported separately. Geometry queries temporarily set
thread DPI awareness and restore it, without changing process-wide awareness.

Mapping requires an exact unambiguous rectangle-size match at capture and read
time. Desktop boxes translate frame coordinates by the CURRENT matching origin.
Movement can therefore update mapping without another inference. Resizing rejects
old geometry until a new matching-size frame has completed inference. Unavailable
geometry is not replaced by a guessed scale. Consumers must gate rendering on
mapping_available. Fresh frame-coordinate detections may remain on geometry
failure, but have no desktop_box. Stale/inactive results expose no drawable data.

Optional future detections can supply keypoints [{x,y,confidence?}] and
skeleton_edges (index pairs). The interface preserves supplied data and translates
points. The existing box-only model/decoder supplies neither skeleton nor pose.
This is an interface contract, not implemented pose estimation.

## Model

Actual path: `C:\Users\amanu\PrecisionAI\models\PHIAI_100K.onnx`.
Size: 37,801,716 bytes. Embedded metadata previously inspected in this chat names
Ultralytics YOLO11s, class {0: Enemy}, task detect, batch 1, 320x320, stride 32,
export version 8.4.208, export date November 10, 2026, dynamic False, end2end False,
and AGPL-3.0. Training config reference /content/Fortnite-2/data.yaml is not local.

Source/historical runtime contract: images float32 [1,3,320,320], output0
[1,5,2100]. Channels are decoded as cx,cy,width,height,confidence. Preprocess is
BGRA/BGR -> RGB, Pillow bilinear aspect-preserving resize, 114 letterbox padding,
divide by 255, contiguous NCHW. Defaults confidence .25 and IoU .45. NMS is Python.
Other model shapes are rejected. No general multi-model loader/catalog exists.

Owner product intent: free YOLO11, paid YOLO26, flagship Fortnite Best described
as 100K-trained, other game/Universal selection options. Tier logic, YOLO26,
flagship filename mapping, and training-count provenance are not established by
current project files. Import metadata summaries instead of weights for Ponder.

## Input subsystem

SendInputBackend provides relative mouse movement, left/right/middle buttons,
virtual-key events, held-input tracking, release attempts, and close.
ViGEmBackend provides virtual Xbox 360 sticks, triggers, buttons, reset, close.
InputManager selects backends and checks capabilities. It does not read physical
controllers or implement target selection, movement policy, smoothing, or a global
hotkey service. It is not connected to LivePipeline in source.

## Environment and development tools

.venv/pyvenv.cfg records Python 3.10.5 and disabled system site packages.
Installed package metadata: windows-capture 2.0.1, pywin32 312, NumPy 2.2.6,
OpenCV 5.0.0.93, Pillow 12.3.0, ONNX 1.23.2, onnxruntime-directml 1.23.0,
vgamepad .2.0. Standard-library unittest/mock implements automated tests.
Other installed records: coloredlogs 15.0.1, flatbuffers 25.12.19,
humanfriendly 10.0, ml_dtypes .6.0, mpmath 1.3.0, packaging 26.3,
protobuf 7.36.2, pyreadline3 3.5.6, sympy 1.14.0,
typing_extensions 4.16.0, pip 26.3, setuptools 58.1.0.

PowerShell and the terminal were used for inspection/testing. No dependency
manifest/lockfile, CI configuration, training/export workflow, or packaging config
was found. Do not upload the virtual environment or infer driver availability from
package records. No UI renderer dependency has been chosen for PrecisionAI here.
