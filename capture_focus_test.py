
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

stats = {"focused": 0, "unfocused": 0}

capture = WindowsCapture(
    cursor_capture=False,
    draw_border=False,
    window_hwnd=hwnd
)

@capture.event
def on_frame_arrived(frame, capture_control):
    if win32gui.GetForegroundWindow() == hwnd:
        stats["focused"] += 1
    else:
        stats["unfocused"] += 1

@capture.event
def on_closed():
    print("\nSelected window closed.")

print(f"\nMonitoring focus for: {title}")
control = capture.start_free_threaded()

previous_focus = None
start = time.perf_counter()

try:
    print("\nTest duration: 20 seconds")
    print("Switch to another window, wait a few seconds, then return.")

    while time.perf_counter() - start < 20:
        is_focused = win32gui.GetForegroundWindow() == hwnd

        if is_focused != previous_focus:
            print("FOCUS ACTIVE" if is_focused else "FOCUS LOST")
            previous_focus = is_focused

        time.sleep(0.1)

finally:
    control.stop()
    control.wait()

print("\nFOCUS TEST RESULTS")
print("-------------------------")
print(f"Window: {title}")
print(f"Frames while focused: {stats['focused']}")
print(f"Frames while unfocused: {stats['unfocused']}")
print("FOCUS TEST FINISHED.")
