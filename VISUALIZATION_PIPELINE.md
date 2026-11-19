# Capture-to-visualization interface

`LivePipeline.start(hwnd)` continues to run native capture and inference on
background threads, without any UI or UI event loop. Its lifetime is owned by
the caller: keep the process running and call `stop()` in a `finally` block.
The existing `get_latest_result()` and `CaptureEngine.get_latest_frame()` APIs
remain available.

Poll `LivePipeline.get_visualization_data(max_age_seconds=0.5)` for an owned,
serializable metadata snapshot (no image pixels). Fields include:

- `schema_version`, `status`, `error`, `frame_sequence`, `inference_timestamp`.
- `frame`: original pixel `width`, `height`, monotonic receipt `timestamp`,
  native WGC `source_timestamp` in 100ns units, backend, and capture-time window
  geometry. The source timestamp is not interchangeable with `perf_counter()`.
- `window`: current HWND, physical desktop window/client/extended-frame
  rectangles, represented as `(left, top, right, bottom)`.
- `frame_age_seconds`, `mapping_available`, `mapping_reason`.
- `detections`: original frame-coordinate boxes/confidences. When mapping is
  available, `desktop_box` and optional `desktop_keypoints` are supplied.

Check `mapping_available` before drawing. Desktop coordinates use physical
pixels, including negative coordinates for secondary monitors. No UI toolkit
logical-pixel conversion is applied. Client bounds are reported separately;
window capture must not be assumed to exclude title bars and decorations.

Mapping requires frame dimensions to match an unambiguous reported capture
rectangle at capture and consumption time. Window movement uses the current
origin. A resize invalidates old-frame mapping until a matching new frame is
processed. Unknown geometry is reported, never replaced with a guessed scale.
Stale frames and inactive/error/stopped states do not expose drawable detections.
Geometry queries are sampled, not synchronized with the compositor; a rapidly
moving/resizing window can still change between sampling and actual rendering.

Optional pose contract: an inference detection may supply `keypoints` as a list
of `{x, y, confidence?}` in original frame pixels and `skeleton_edges` as index
pairs. Supplied data is retained and points are translated to desktop pixels.
The existing model supplies boxes only: no keypoints or skeleton are invented.
An actual pose-model decoder remains future work.

`CaptureEngine.get_latest_frame_packet()` atomically returns the read-only
image, sequence, and copied metadata from one callback. Timestamp and geometry
must come from this packet rather than separate latest-frame reads.

Tests: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`.
Tests use synthetic frames/backends for deterministic movement/resizing and
delivery checks; they do not open windows or replace the production backend.
Native WGC/DPI alignment should additionally be checked on the deployment
desktop, including mixed-DPI monitors and decorated/borderless target windows.

No transparent window, renderer, click-through behavior, hotkey, or input
automation is implemented by this interface.
