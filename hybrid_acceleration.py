"""Standalone detection tracking/prediction, independent of any game or model backend.

Coordinates are pixel-space xyxy. Track IDs are stable while matched. No I/O.
"""
from dataclasses import dataclass
from typing import Iterable
import math
import time


@dataclass(frozen=True)
class Detection:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float = 1.0
    label: int = 0

    @property
    def center(self):
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)


@dataclass(frozen=True)
class TrackResult:
    id: int
    detection: Detection
    predicted_center: tuple[float, float]
    velocity_px_s: tuple[float, float]
    age_frames: int
    missed_frames: int


@dataclass
class _Track:
    id: int
    detection: Detection
    cx: float
    cy: float
    vx: float
    vy: float
    last_seen: float
    age: int = 1
    missed: int = 0


class HybridTracker:
    """Greedy gated association with alpha-beta smoothing and bounded prediction.

    update(detections, timestamp) accepts any YOLO adapter's detections.
    Set prediction_ms=0 for filtered tracking without forward prediction.
    """

    def __init__(self, max_distance_px=100.0, max_missed_frames=5,
                 alpha=0.85, beta=0.15, prediction_ms=16.0, max_prediction_ms=50.0):
        if max_distance_px <= 0 or max_missed_frames < 0:
            raise ValueError('Invalid matching limits')
        if not (0 <= alpha <= 1 and 0 <= beta <= 1):
            raise ValueError('alpha and beta must be in [0, 1]')
        if not (0 <= prediction_ms <= max_prediction_ms):
            raise ValueError('Invalid prediction horizon')
        self.max_distance_px = max_distance_px
        self.max_missed_frames = max_missed_frames
        self.alpha = alpha
        self.beta = beta
        self.prediction_ms = prediction_ms
        self.max_prediction_ms = max_prediction_ms
        self._tracks: dict[int, _Track] = {}
        self._next_id = 1
        self._last_timestamp = None

    def reset(self):
        self._tracks.clear()
        self._next_id = 1
        self._last_timestamp = None

    def update(self, detections: Iterable[Detection], timestamp: float | None = None) -> list[TrackResult]:
        now = time.monotonic() if timestamp is None else float(timestamp)
        if not math.isfinite(now) or (self._last_timestamp is not None and now <= self._last_timestamp):
            raise ValueError('Timestamps must be finite and strictly increasing')
        self._last_timestamp = now
        observations = list(detections)
        for d in observations:
            if not isinstance(d, Detection) or not all(map(math.isfinite, (d.x1, d.y1, d.x2, d.y2, d.confidence))):
                raise ValueError('Expected finite Detection objects')
            if d.x2 < d.x1 or d.y2 < d.y1:
                raise ValueError('Invalid detection box')

        candidates = []
        for track_id, tr in self._tracks.items():
            dt = max(now - tr.last_seen, 0.0)
            px, py = tr.cx + tr.vx * dt, tr.cy + tr.vy * dt
            for index, d in enumerate(observations):
                if tr.detection.label != d.label:
                    continue
                x, y = d.center
                distance = math.hypot(x - px, y - py)
                if distance <= self.max_distance_px:
                    candidates.append((distance, track_id, index))
        used_tracks, used_detections = set(), set()
        for _, track_id, index in sorted(candidates):
            if track_id in used_tracks or index in used_detections:
                continue
            used_tracks.add(track_id)
            used_detections.add(index)
            tr = self._tracks[track_id]
            d = observations[index]
            dt = now - tr.last_seen
            px, py = tr.cx + tr.vx * dt, tr.cy + tr.vy * dt
            ox, oy = d.center
            rx, ry = ox - px, oy - py
            tr.cx, tr.cy = px + self.alpha * rx, py + self.alpha * ry
            tr.vx += self.beta * rx / dt
            tr.vy += self.beta * ry / dt
            tr.last_seen = now
            tr.detection = d
            tr.age += 1
            tr.missed = 0
        for track_id in list(self._tracks):
            if track_id not in used_tracks:
                self._tracks[track_id].missed += 1
                if self._tracks[track_id].missed > self.max_missed_frames:
                    del self._tracks[track_id]
        for index, d in enumerate(observations):
            if index not in used_detections:
                cx, cy = d.center
                track_id = self._next_id
                self._next_id += 1
                self._tracks[track_id] = _Track(track_id, d, cx, cy, 0.0, 0.0, now)
        horizon = self.prediction_ms / 1000
        return [TrackResult(t.id, t.detection,
                            (t.cx + t.vx * horizon, t.cy + t.vy * horizon),
                            (t.vx, t.vy), t.age, t.missed)
                for t in sorted(self._tracks.values(), key=lambda t: t.id)
                if t.missed == 0]
