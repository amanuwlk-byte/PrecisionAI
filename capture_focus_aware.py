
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

state = {
    "active": False,
    "status": None,
    "processed": 0,
    "discarded": 0,
    "saved": False,
    "closed": False
}

capture = WindowsCapture(
    cursor_capture=False,
    draw_border=False,
    window_hwnd=hwnd
)

@capture.event
def on_frame_arrived(frame, capture_control):
    if state["active"]:
        state["processed"] += 1

        if not state["saved"]:
            frame.save_as_image("capture_focus_aware.png")
            state["saved"] = True
    else:
        state["discarded"] += 1

@capture.event
def on_closed():
    state["closed"] = True
    print("\nWGC capture session closed.")

print(f"\nSelected window: {title}")
print("Starting focus-aware capture...")
print("You have 30 seconds to test focus changes.")

control = capture.start_free_threaded()
start = time.perf_counter()

try:
    while time.perf_counter() - start < 30:
        if not win32gui.IsWindow(hwnd):
            status = "CLOSED"
        elif win32gui.IsIconic(hwnd):
            status = "MINIMIZED"
        elif win32gui.GetForegroundWindow() == hwnd:
            status = "ACTIVE"
        else:
            status = "FOCUS LOST"

        state["active"] = status == "ACTIVE"

        if status != state["status"]:
            print(status)
            state["status"] = status

        if status == "CLOSED" or state["closed"]:
            break

        time.sleep(0.05)

finally:
    state["active"] = False
    control.stop()
    control.wait()

elapsed = time.perf_counter() - start

print("\nFOCUS-AWARE CAPTURE RESULTS")
print("---------------------------")
print(f"Window: {title}")
print(f"Duration: {elapsed:.2f} seconds")
print(f"Frames processed: {state['processed']}")
print(f"Frames discarded: {state['discarded']}")
print(f"First active frame saved: {state['saved']}")
print("TEST FINISHED.")
