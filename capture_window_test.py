
import win32gui
from windows_capture import WindowsCapture

windows = []

def enumerate_windows(hwnd, _):
    if win32gui.IsWindowVisible(hwnd):
        title = win32gui.GetWindowText(hwnd).strip()

        if title:
            windows.append((hwnd, title))

win32gui.EnumWindows(enumerate_windows, None)

if not windows:
    print("No application windows found.")
    raise SystemExit

print("\nAVAILABLE WINDOWS\n")

for index, (hwnd, title) in enumerate(windows):
    print(f"{index}: {title} | HWND: {hwnd}")

try:
    selection = int(input("\nEnter the window number to capture: "))
    hwnd, title = windows[selection]
except (ValueError, IndexError):
    print("Invalid selection.")
    raise SystemExit

print(f"\nSelected: {title}")
print("Starting Windows Graphics Capture...")

capture = WindowsCapture(
    cursor_capture=False,
    draw_border=False,
    window_hwnd=hwnd
)

@capture.event
def on_frame_arrived(frame, capture_control):
    frame.save_as_image("capture_test.png")

    print(
        f"\nCapture successful!"
        f"\nWindow: {title}"
        f"\nResolution: {frame.width}x{frame.height}"
        f"\nSaved: capture_test.png"
    )

    capture_control.stop()

@capture.event
def on_closed():
    print("Capture session closed.")

capture.start()
