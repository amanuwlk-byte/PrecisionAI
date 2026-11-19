
import os
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw

MODEL_PATH = os.path.join("models", "PHIAI_100K.onnx")
IMAGE_PATH = "test_image_2.png"
IMAGE_SIZE = 320
CONF_THRESHOLD = 0.01
IOU_THRESHOLD = 0.45

# --------------------------------------------------
# Preprocessing methods
# Each method returns:
# model_input, coordinate-restoration function
# --------------------------------------------------

def prepare_letterbox(image):
    width, height = image.size
    scale = min(IMAGE_SIZE / width, IMAGE_SIZE / height)

    new_width = round(width * scale)
    new_height = round(height * scale)

    resized = image.resize(
        (new_width, new_height),
        Image.Resampling.BILINEAR
    )

    canvas = Image.new(
        "RGB",
        (IMAGE_SIZE, IMAGE_SIZE),
        (114, 114, 114)
    )

    left = round((IMAGE_SIZE - new_width) / 2)
    top = round((IMAGE_SIZE - new_height) / 2)
    canvas.paste(resized, (left, top))

    def restore(box):
        x1, y1, x2, y2 = box
        return (
            (x1 - left) / scale,
            (y1 - top) / scale,
            (x2 - left) / scale,
            (y2 - top) / scale
        )

    return canvas, restore


def prepare_stretch(image):
    width, height = image.size

    resized = image.resize(
        (IMAGE_SIZE, IMAGE_SIZE),
        Image.Resampling.BILINEAR
    )

    def restore(box):
        x1, y1, x2, y2 = box
        return (
            x1 * width / IMAGE_SIZE,
            y1 * height / IMAGE_SIZE,
            x2 * width / IMAGE_SIZE,
            y2 * height / IMAGE_SIZE
        )

    return resized, restore


def prepare_center_crop(image):
    width, height = image.size
    side = min(width, height)

    left = (width - side) // 2
    top = (height - side) // 2

    cropped = image.crop((
        left,
        top,
        left + side,
        top + side
    ))

    resized = cropped.resize(
        (IMAGE_SIZE, IMAGE_SIZE),
        Image.Resampling.BILINEAR
    )

    def restore(box):
        x1, y1, x2, y2 = box
        return (
            x1 * side / IMAGE_SIZE + left,
            y1 * side / IMAGE_SIZE + top,
            x2 * side / IMAGE_SIZE + left,
            y2 * side / IMAGE_SIZE + top
        )

    return resized, restore


# --------------------------------------------------
# Convert image into model input
# --------------------------------------------------

def make_tensor(image):
    array = np.asarray(image, dtype=np.float32) / 255.0
    array = np.transpose(array, (2, 0, 1))
    return np.expand_dims(array, axis=0)


# --------------------------------------------------
# Non-Maximum Suppression
# --------------------------------------------------

def calculate_iou(box_a, box_b):
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b

    ix1 = max(ax1, bx1)
    iy1 = max(ay1, by1)
    ix2 = min(ax2, bx2)
    iy2 = min(ay2, by2)

    intersection = max(0, ix2 - ix1) * max(0, iy2 - iy1)

    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)

    union = area_a + area_b - intersection

    return intersection / union if union > 0 else 0


def run_nms(boxes, scores):
    order = np.argsort(scores)[::-1]
    kept = []

    while len(order) > 0:
        current = order[0]
        kept.append(current)

        remaining = []

        for index in order[1:]:
            if calculate_iou(boxes[current], boxes[index]) < IOU_THRESHOLD:
                remaining.append(index)

        order = np.array(remaining, dtype=np.int64)

    return kept


# --------------------------------------------------
# Detection and coordinate restoration
# --------------------------------------------------

def detect(session, original, prepare_function):
    processed, restore = prepare_function(original)
    tensor = make_tensor(processed)

    output = session.run(
        ["output0"],
        {"images": tensor}
    )[0]

    predictions = output[0].T

    scores = predictions[:, 4]
    candidate_indices = np.where(scores >= CONF_THRESHOLD)[0]

    boxes = []
    candidate_scores = []

    for index in candidate_indices:
        cx, cy, width, height, confidence = predictions[index]

        box = (
            cx - width / 2,
            cy - height / 2,
            cx + width / 2,
            cy + height / 2
        )

        box = restore(box)

        x1, y1, x2, y2 = box

        x1 = max(0, min(original.width, x1))
        y1 = max(0, min(original.height, y1))
        x2 = max(0, min(original.width, x2))
        y2 = max(0, min(original.height, y2))

        if x2 <= x1 or y2 <= y1:
            continue

        boxes.append((x1, y1, x2, y2))
        candidate_scores.append(float(confidence))

    if not boxes:
        return [], []

    boxes = np.array(boxes, dtype=np.float32)
    candidate_scores = np.array(candidate_scores, dtype=np.float32)

    kept = run_nms(boxes, candidate_scores)

    return boxes[kept], candidate_scores[kept]


# --------------------------------------------------
# Main comparison
# --------------------------------------------------

def main():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    if not os.path.exists(IMAGE_PATH):
        raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

    print("Loading model...")
    session = ort.InferenceSession(
        MODEL_PATH,
        providers=[
            "DmlExecutionProvider",
            "CPUExecutionProvider"
        ]
    )

    print("Active providers:", session.get_providers())

    original = Image.open(IMAGE_PATH).convert("RGB")
    print("Original image dimensions:", original.size)

    methods = [
        ("Letterbox", prepare_letterbox),
        ("Center Crop", prepare_center_crop),
        ("Stretch", prepare_stretch)
    ]

    results = []

    for name, prepare_function in methods:
        print(f"\nTesting {name}...")

        boxes, scores = detect(
            session,
            original,
            prepare_function
        )

        annotated = original.copy()
        draw = ImageDraw.Draw(annotated)

        for box, score in zip(boxes, scores):
            coordinates = tuple(int(round(v)) for v in box)

            draw.rectangle(
                coordinates,
                outline="red",
                width=4
            )

            draw.text(
                (coordinates[0], max(0, coordinates[1] - 20)),
                f"Enemy {score:.3f}",
                fill="red"
            )

        output_name = f"stage_b_{name.lower().replace(' ', '_')}.jpg"
        annotated.save(output_name)

        results.append((name, annotated))

        print("Detections after NMS:", len(boxes))

        for box, score in zip(boxes, scores):
            print(
                "Box:",
                tuple(round(float(v), 1) for v in box),
                "Confidence:",
                round(float(score), 6)
            )

        print("Saved:", output_name)

    # Create a side-by-side comparison image.
    panel_width = 640
    panel_height = round(
        original.height * panel_width / original.width
    )

    comparison = Image.new(
        "RGB",
        (panel_width * 3, panel_height + 35),
        "white"
    )

    draw = ImageDraw.Draw(comparison)

    for index, (name, image) in enumerate(results):
        preview = image.resize(
            (panel_width, panel_height),
            Image.Resampling.BILINEAR
        )

        x = index * panel_width
        comparison.paste(preview, (x, 35))
        draw.text((x + 10, 10), name, fill="black")

    comparison.save("stage_b_preprocessing_comparison.jpg")

    print("\nComparison saved:")
    print("stage_b_preprocessing_comparison.jpg")
    print("\nSTAGE B COMPARISON FINISHED.")


if __name__ == "__main__":
    main()
