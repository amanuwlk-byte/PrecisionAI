
import time
import win32gui
from windows_capture import WindowsCapture

windows = []

def enumerate_windows(hwnd, _):
    if win32gui.IsWindowVisible(hwnd):
        title = win32gui.GetWindowText(hwnd).strip()
        if title:
            windows.append((hwnd, title))

win32gui.EnumWindows(enumerate_windows, None)

print("\nAVAILABLE WINDOWS\n")

for index, (hwnd, title) in enumerate(windows):
    print(f"{index}: {title} | HWND: {hwnd}")

try:
    selection = int(input("\nSelect a window: "))
    hwnd, title = windows[selection]
except (ValueError, IndexError):
    print("Invalid selection.")
    raise SystemExit

print(f"\nSelected: {title}")

stats = {
    "frames": 0,
    "width": 0,
    "height": 0,
    "first_frame_saved": False
}

capture = WindowsCapture(
    cursor_capture=False,
    draw_border=False,
    window_hwnd=hwnd
)

@capture.event
def on_frame_arrived(frame, capture_control):
    stats["frames"] += 1
    stats["width"] = frame.width
    stats["height"] = frame.height

    if not stats["first_frame_saved"]:
        frame.save_as_image("capture_stream_latest.png")
        stats["first_frame_saved"] = True

@capture.event
def on_closed():
    print("\nSelected window closed.")

print("\nStarting continuous capture...")
control = capture.start_free_threaded()

start_time = time.perf_counter()

try:
    print("Capturing for 10 seconds. Move or scroll the selected window.")
    time.sleep(10)
finally:
    control.stop()
    control.wait()

elapsed = time.perf_counter() - start_time
frames = stats["frames"]

print("\nCAPTURE RESULTS")
print("-------------------------")
print(f"Window: {title}")
print(f"Resolution: {stats['width']}x{stats['height']}")
print(f"Frames received: {frames}")
print(f"Test duration: {elapsed:.2f} seconds")
print(f"Average frame delivery: {frames / elapsed:.2f} FPS")
print(f"First frame saved: {stats['first_frame_saved']}")
print("\nCONTINUOUS CAPTURE TEST FINISHED.")
