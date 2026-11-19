
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image


class InferenceEngine:
    """
    Precision AI YOLO inference engine.

    Model input:
        images [1, 3, 320, 320]

    Model output:
        output0 [1, 5, 2100]

    Output channels:
        cx, cy, width, height, confidence
    """

    def __init__(
        self,
        model_path=None,
        confidence_threshold=0.25,
        iou_threshold=0.45
    ):
        project_dir = Path(__file__).resolve().parent

        if model_path is None:
            model_path = project_dir / "models" / "PHIAI_100K.onnx"

        self.model_path = str(model_path)
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold

        self.input_size = 320
        self.class_name = "Enemy"

        self.session = self._create_session()

        inputs = self.session.get_inputs()
        outputs = self.session.get_outputs()

        if len(inputs) != 1 or len(outputs) != 1:
            raise RuntimeError("Unexpected model input/output count.")

        self.input_name = inputs[0].name
        self.output_name = outputs[0].name

        if inputs[0].shape != [1, 3, 320, 320]:
            raise RuntimeError(
                f"Unexpected model input shape: {inputs[0].shape}"
            )

        if outputs[0].shape != [1, 5, 2100]:
            raise RuntimeError(
                f"Unexpected model output shape: {outputs[0].shape}"
            )

    def _create_session(self):
        """Create the ONNX Runtime session with DirectML preference."""

        options = ort.SessionOptions()

        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        options.enable_mem_pattern = False

        available = ort.get_available_providers()

        providers = []

        if "DmlExecutionProvider" in available:
            providers.append("DmlExecutionProvider")

        providers.append("CPUExecutionProvider")

        return ort.InferenceSession(
            self.model_path,
            sess_options=options,
            providers=providers
        )

    @property
    def active_providers(self):
        """Return the providers assigned to this session."""

        return self.session.get_providers()

    def preprocess(self, frame):
        """
        Convert a BGRA/BGR frame into a normalized RGB NCHW tensor.

        Uses Pillow bilinear resizing to match Stage B preprocessing.

        Returns:
            tensor, scale, pad_x, pad_y, original_width, original_height
        """

        if frame is None or frame.size == 0:
            raise ValueError("Input frame is empty.")

        if frame.ndim != 3:
            raise ValueError("Expected a three-dimensional image.")

        if frame.shape[2] == 4:
            image = cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)

        elif frame.shape[2] == 3:
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        else:
            raise ValueError("Expected a BGR or BGRA image.")

        original_height, original_width = image.shape[:2]

        scale = min(
            self.input_size / original_width,
            self.input_size / original_height
        )

        resized_width = round(original_width * scale)
        resized_height = round(original_height * scale)

        # Match Stage B Pillow bilinear interpolation.
        pil_image = Image.fromarray(image)

        resized = pil_image.resize(
            (resized_width, resized_height),
            Image.Resampling.BILINEAR
        )

        resized = np.asarray(resized)

        # Match Stage B letterbox padding.
        pad_width = self.input_size - resized_width
        pad_height = self.input_size - resized_height

        pad_x = round(pad_width / 2)
        pad_y = round(pad_height / 2)

        canvas = np.full(
            (self.input_size, self.input_size, 3),
            114,
            dtype=np.uint8
        )

        canvas[
            pad_y:pad_y + resized_height,
            pad_x:pad_x + resized_width
        ] = resized

        tensor = canvas.astype(np.float32) / 255.0

        # HWC -> CHW -> NCHW
        tensor = np.transpose(tensor, (2, 0, 1))
        tensor = np.expand_dims(tensor, axis=0)
        tensor = np.ascontiguousarray(tensor)

        return (
            tensor,
            scale,
            pad_x,
            pad_y,
            original_width,
            original_height
        )

    def _nms(self, boxes, scores):
        """Apply class-agnostic Non-Maximum Suppression."""

        if len(boxes) == 0:
            return []

        boxes = np.asarray(boxes, dtype=np.float32)
        scores = np.asarray(scores, dtype=np.float32)

        x1 = boxes[:, 0]
        y1 = boxes[:, 1]
        x2 = boxes[:, 2]
        y2 = boxes[:, 3]

        areas = (
            np.maximum(0, x2 - x1) *
            np.maximum(0, y2 - y1)
        )

        order = np.argsort(scores)[::-1]
        keep = []

        while order.size > 0:
            current = order[0]
            keep.append(int(current))

            if order.size == 1:
                break

            remaining = order[1:]

            xx1 = np.maximum(x1[current], x1[remaining])
            yy1 = np.maximum(y1[current], y1[remaining])
            xx2 = np.minimum(x2[current], x2[remaining])
            yy2 = np.minimum(y2[current], y2[remaining])

            intersection = (
                np.maximum(0, xx2 - xx1) *
                np.maximum(0, yy2 - yy1)
            )

            union = (
                areas[current] +
                areas[remaining] -
                intersection
            )

            iou = intersection / np.maximum(union, 1e-7)

            remaining = remaining[iou <= self.iou_threshold]

            order = remaining

        return keep

    def decode(self, output, metadata):
        """Decode model output and map boxes to original frame coordinates."""

        (
            _tensor,
            scale,
            pad_x,
            pad_y,
            original_width,
            original_height
        ) = metadata

        predictions = np.asarray(output)

        if predictions.shape != (1, 5, 2100):
            raise ValueError(
                f"Unexpected inference output shape: {predictions.shape}"
            )

        predictions = predictions[0].T

        scores = predictions[:, 4]

        valid = (
            np.isfinite(predictions).all(axis=1) &
            (scores >= self.confidence_threshold)
        )

        predictions = predictions[valid]

        if predictions.size == 0:
            return []

        boxes = predictions[:, :4].copy()
        scores = predictions[:, 4].copy()

        # Convert center-based boxes to corner coordinates.
        x1 = boxes[:, 0] - boxes[:, 2] / 2
        y1 = boxes[:, 1] - boxes[:, 3] / 2
        x2 = boxes[:, 0] + boxes[:, 2] / 2
        y2 = boxes[:, 1] + boxes[:, 3] / 2

        # Remove letterbox padding and reverse the resize.
        x1 = (x1 - pad_x) / scale
        y1 = (y1 - pad_y) / scale
        x2 = (x2 - pad_x) / scale
        y2 = (y2 - pad_y) / scale

        boxes = np.column_stack((x1, y1, x2, y2))

        # Clip coordinates to the original image.
        boxes[:, [0, 2]] = np.clip(
            boxes[:, [0, 2]], 0, original_width
        )

        boxes[:, [1, 3]] = np.clip(
            boxes[:, [1, 3]], 0, original_height
        )

        valid_boxes = (
            (boxes[:, 2] > boxes[:, 0]) &
            (boxes[:, 3] > boxes[:, 1])
        )

        boxes = boxes[valid_boxes]
        scores = scores[valid_boxes]

        if len(boxes) == 0:
            return []

        keep = self._nms(boxes, scores)

        detections = []

        for index in keep:
            x1, y1, x2, y2 = boxes[index]

            detections.append({
                "class_id": 0,
                "class_name": self.class_name,
                "confidence": float(scores[index]),
                "x1": float(x1),
                "y1": float(y1),
                "x2": float(x2),
                "y2": float(y2),
                "width": float(x2 - x1),
                "height": float(y2 - y1)
            })

        return detections

    def infer(self, frame):
        """Run the complete preprocessing and inference pipeline."""

        metadata = self.preprocess(frame)

        tensor = metadata[0]

        output = self.session.run(
            [self.output_name],
            {self.input_name: tensor}
        )[0]

        return self.decode(output, metadata)


