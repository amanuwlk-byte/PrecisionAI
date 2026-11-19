
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw

MODEL_PATH = r"models\PHIAI_100K.onnx"
IMAGE_PATH = r"test_image.jpg"
OUTPUT_PATH = r"stage_b_result.jpg"

IMAGE_SIZE = 320
CONF_THRESHOLD = 0.01
IOU_THRESHOLD = 0.45


def letterbox(image, size=320):
    original_width, original_height = image.size

    ratio = min(size / original_width, size / original_height)

    new_width = round(original_width * ratio)
    new_height = round(original_height * ratio)

    resized = image.resize(
        (new_width, new_height),
        Image.Resampling.BILINEAR
    )

    pad_width = size - new_width
    pad_height = size - new_height

    left = round(pad_width / 2 - 0.1)
    top = round(pad_height / 2 - 0.1)

    canvas = Image.new("RGB", (size, size), (114, 114, 114))
    canvas.paste(resized, (left, top))

    image_array = np.asarray(canvas, dtype=np.float32) / 255.0
    image_array = np.transpose(image_array, (2, 0, 1))
    image_array = np.expand_dims(image_array, axis=0)

    return image_array, ratio, left, top


def calculate_iou(box, boxes):
    x1 = np.maximum(box[0], boxes[:, 0])
    y1 = np.maximum(box[1], boxes[:, 1])
    x2 = np.minimum(box[2], boxes[:, 2])
    y2 = np.minimum(box[3], boxes[:, 3])

    intersection = np.maximum(0, x2 - x1) * np.maximum(0, y2 - y1)

    area_box = (
        (box[2] - box[0]) *
        (box[3] - box[1])
    )

    area_boxes = (
        (boxes[:, 2] - boxes[:, 0]) *
        (boxes[:, 3] - boxes[:, 1])
    )

    union = area_box + area_boxes - intersection

    return intersection / np.maximum(union, 1e-7)


def non_max_suppression(boxes, scores, threshold):
    order = np.argsort(scores)[::-1]
    kept = []

    while len(order) > 0:
        current = order[0]
        kept.append(current)

        if len(order) == 1:
            break

        remaining = order[1:]
        ious = calculate_iou(boxes[current], boxes[remaining])

        order = remaining[ious <= threshold]

    return kept


def main():
    print("=" * 60)
    print("PRECISION AI - STAGE B IMAGE TEST")
    print("=" * 60)

    image = Image.open(IMAGE_PATH).convert("RGB")
    original_width, original_height = image.size

    print("\nOriginal image:", image.size)

    input_tensor, ratio, pad_x, pad_y = letterbox(
        image, IMAGE_SIZE
    )

    print("Model input:", input_tensor.shape)
    print("Letterbox ratio:", ratio)
    print("Padding:", pad_x, pad_y)

    options = ort.SessionOptions()

    session = ort.InferenceSession(
        MODEL_PATH,
        sess_options=options,
        providers=[
            "DmlExecutionProvider",
            "CPUExecutionProvider"
        ]
    )

    print("\nExecution providers:", session.get_providers())

    input_meta = session.get_inputs()[0]
    output_meta = session.get_outputs()[0]

    output = session.run(
        [output_meta.name],
        {input_meta.name: input_tensor}
    )[0]

    print("Raw output shape:", output.shape)

    if output.shape != (1, 5, 2100):
        raise ValueError(
            f"Unexpected output shape: {output.shape}"
        )

    predictions = output[0].T

    scores = predictions[:, 4]

    print("\nConfidence statistics:")
    print("Minimum:", float(scores.min()))
    print("Maximum:", float(scores.max()))
    print("Mean:", float(scores.mean()))

    candidate_indices = np.where(
        scores >= CONF_THRESHOLD
    )[0]

    print(
        f"\nCandidates above {CONF_THRESHOLD}:",
        len(candidate_indices)
    )

    if len(candidate_indices) == 0:
        print("No candidates passed the confidence threshold.")
        return

    candidates = predictions[candidate_indices]

    centers_x = candidates[:, 0]
    centers_y = candidates[:, 1]
    widths = candidates[:, 2]
    heights = candidates[:, 3]

    boxes = np.column_stack((
        centers_x - widths / 2,
        centers_y - heights / 2,
        centers_x + widths / 2,
        centers_y + heights / 2
    ))

    candidate_scores = candidates[:, 4]

    top_indices = np.argsort(candidate_scores)[::-1][:10]

    print("\nTop 10 raw predictions (model coordinates):")

    for rank, index in enumerate(top_indices, start=1):
        print(
            f"{rank}. Confidence={candidate_scores[index]:.6f} "
            f"Box={boxes[index].round(2).tolist()}"
        )

    valid = (
        (boxes[:, 2] > boxes[:, 0]) &
        (boxes[:, 3] > boxes[:, 1])
    )

    boxes = boxes[valid]
    candidate_scores = candidate_scores[valid]

    kept_indices = non_max_suppression(
        boxes,
        candidate_scores,
        IOU_THRESHOLD
    )

    print("\nDetections after NMS:", len(kept_indices))

    result = image.copy()
    draw = ImageDraw.Draw(result)

    for index in kept_indices:
        box = boxes[index].copy()

        # Reverse letterbox transformation.
        box[[0, 2]] = (box[[0, 2]] - pad_x) / ratio
        box[[1, 3]] = (box[[1, 3]] - pad_y) / ratio

        box[[0, 2]] = np.clip(
            box[[0, 2]], 0, original_width
        )
        box[[1, 3]] = np.clip(
            box[[1, 3]], 0, original_height
        )

        x1, y1, x2, y2 = box.tolist()
        confidence = float(candidate_scores[index])

        draw.rectangle(
            (x1, y1, x2, y2),
            outline="red",
            width=3
        )

        draw.text(
            (x1, max(0, y1 - 18)),
            f"Enemy {confidence:.3f}",
            fill="red"
        )

        print(
            f"Final box: "
            f"({x1:.1f}, {y1:.1f}, {x2:.1f}, {y2:.1f}) "
            f"Confidence: {confidence:.6f}"
        )

    result.save(OUTPUT_PATH, quality=95)

    print("\nAnnotated image saved:", OUTPUT_PATH)
    print("\nSTAGE B TEST FINISHED.")


if __name__ == "__main__":
    main()
