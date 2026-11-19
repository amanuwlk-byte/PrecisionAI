
import cv2
import numpy as np
from PIL import Image
from inference_engine import InferenceEngine

IMAGE_PATH = "test_image_2.png"
SIZE = 320

engine = InferenceEngine()

# Load the same image through both image-processing paths.
pil_image = Image.open(IMAGE_PATH).convert("RGB")
cv_image = cv2.imread(IMAGE_PATH)

if cv_image is None:
    raise FileNotFoundError(IMAGE_PATH)

# Original Stage B Pillow letterbox preprocessing.
width, height = pil_image.size
scale = min(SIZE / width, SIZE / height)

new_width = round(width * scale)
new_height = round(height * scale)

resized = pil_image.resize(
    (new_width, new_height),
    Image.Resampling.BILINEAR
)

left = round((SIZE - new_width) / 2)
top = round((SIZE - new_height) / 2)

canvas = Image.new("RGB", (SIZE, SIZE), (114, 114, 114))
canvas.paste(resized, (left, top))

pil_tensor = np.asarray(canvas, dtype=np.float32) / 255.0
pil_tensor = np.transpose(pil_tensor, (2, 0, 1))
pil_tensor = np.expand_dims(pil_tensor, axis=0)

# New engine's OpenCV preprocessing.
cv_tensor, cv_scale, cv_left, cv_top, *_ = engine.preprocess(cv_image)

# Compare the actual model input tensors.
tensor_diff = np.abs(pil_tensor - cv_tensor)

print("=" * 55)
print("PREPROCESSING COMPARISON")
print("=" * 55)
print("Image dimensions:", pil_image.size)
print("Pillow resize:", (new_width, new_height))
print("Pillow padding:", (left, top))
print("OpenCV resize:", (
    round(cv_image.shape[1] * cv_scale),
    round(cv_image.shape[0] * cv_scale)
))
print("OpenCV padding:", (cv_left, cv_top))
print("Maximum tensor difference:", float(tensor_diff.max()))
print("Mean tensor difference:", float(tensor_diff.mean()))
print("Different tensor values:", int(np.count_nonzero(tensor_diff)))

# Run both tensors through the exact same model session.
output_pil = engine.session.run(
    [engine.output_name],
    {engine.input_name: pil_tensor}
)[0]

output_cv = engine.session.run(
    [engine.output_name],
    {engine.input_name: cv_tensor}
)[0]

scores_pil = output_pil[0, 4, :]
scores_cv = output_cv[0, 4, :]

print("\nMODEL OUTPUT COMPARISON")
print("Pillow maximum confidence:", float(scores_pil.max()))
print("OpenCV maximum confidence:", float(scores_cv.max()))
print("Pillow highest prediction index:", int(scores_pil.argmax()))
print("OpenCV highest prediction index:", int(scores_cv.argmax()))
print("Maximum raw output difference:", float(
    np.abs(output_pil - output_cv).max()
))

print("\nTOP 5 CONFIDENCES")

print("Pillow:", np.sort(scores_pil)[-5:][::-1])
print("OpenCV:", np.sort(scores_cv)[-5:][::-1])

# Isolate source-image conversion from resize differences.
cv_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)

source_diff = np.abs(
    np.asarray(pil_image, dtype=np.int16) -
    cv_rgb.astype(np.int16)
)

opencv_resized_same_source = cv2.resize(
    cv_rgb,
    (new_width, new_height),
    interpolation=cv2.INTER_LINEAR
)

pillow_resized_array = np.asarray(resized)

resize_diff = np.abs(
    pillow_resized_array.astype(np.int16) -
    opencv_resized_same_source.astype(np.int16)
)

print("\nSOURCE IMAGE COMPARISON")
print("Maximum source pixel difference:", int(source_diff.max()))
print("Different source values:", int(np.count_nonzero(source_diff)))

print("\nRESIZE ALGORITHM COMPARISON")
print("Maximum resize pixel difference:", int(resize_diff.max()))
print("Mean resize pixel difference:", float(resize_diff.mean()))
print("Different resized values:", int(np.count_nonzero(resize_diff)))

print("\nCOMPARISON COMPLETE")
