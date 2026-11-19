"""UI-independent, serializable visualization snapshots.

All timestamps use time.perf_counter() seconds. Frame boxes/keypoints are in
original capture pixels (not model pixels). Desktop coordinates are physical
pixels and may be negative on monitors left/above the primary monitor.
Optional keypoints use [{x, y, confidence?}, ...]; skeleton_edges are index pairs.
No keypoints or skeleton topology are synthesized from detection boxes.
"""

from copy import deepcopy
import time


def capture_rect(geometry, width, height):
    """Resolve only exact-size capture regions; reject ambiguous origins."""
    if not geometry:
        return None
    matches = []
    for name in ("extended_frame_rect", "window_rect", "client_rect"):
        rect = geometry.get(name)
        if rect and (rect[2] - rect[0], rect[3] - rect[1]) == (width, height):
            matches.append(tuple(rect))
    return matches[0] if matches and len(set(matches)) == 1 else None


def build_visualization(result, frame_metadata, current_geometry,
                        max_age_seconds=0.5, now=None):
    """Return an owned snapshot. Resize/stale/inactive data is not drawable.

    Movement translates boxes using current bounds. Resizing invalidates mapping
    until a frame captured with the new dimensions has completed inference.
    """
    if max_age_seconds <= 0:
        raise ValueError("max_age_seconds must be positive")
    now = time.perf_counter() if now is None else now
    metadata = deepcopy(frame_metadata)
    snapshot = {"schema_version": 1, "status": result["status"],
                "frame_sequence": result["frame_sequence"],
                "frame": metadata, "window": deepcopy(current_geometry),
                "inference_timestamp": result["inference_timestamp"],
                "error": result["error"], "mapping_available": False,
                "mapping_reason": "no_frame", "detections": []}
    if metadata is None:
        return snapshot
    age = now - metadata["timestamp"]
    snapshot["frame_age_seconds"] = max(0.0, age)
    if result["status"] != "ACTIVE":
        snapshot["mapping_reason"] = "inactive"
        return snapshot
    if age < 0 or age > max_age_seconds:
        snapshot["mapping_reason"] = "stale_frame"
        return snapshot
    width, height = metadata["width"], metadata["height"]
    original = capture_rect(metadata["window"], width, height)
    current = capture_rect(current_geometry, width, height)
    if (original is None or current is None or
            metadata["window"]["hwnd"] != current_geometry["hwnd"]):
        snapshot["mapping_reason"] = "geometry_unavailable_or_resized"
        # Frame-space detections remain available without invented desktop data.
        snapshot["detections"] = deepcopy(result["detections"])
        return snapshot
    snapshot.update(mapping_available=True, mapping_reason=None,
                    desktop_capture_rect=current)
    for detection in result["detections"]:
        item = deepcopy(detection)
        item["desktop_box"] = {
            "x1": current[0] + item["x1"], "y1": current[1] + item["y1"],
            "x2": current[0] + item["x2"], "y2": current[1] + item["y2"]}
        keypoints = item.get("keypoints")
        item["desktop_keypoints"] = None if keypoints is None else [
            dict(point, x=current[0] + point["x"], y=current[1] + point["y"])
            for point in keypoints]
        snapshot["detections"].append(item)
    return snapshot
