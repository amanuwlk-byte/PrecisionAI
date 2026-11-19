
import time
import win32gui
import win32process


def get_info(hwnd):
    if not hwnd:
        return "No foreground window"

    title = win32gui.GetWindowText(hwnd)
    _, pid = win32process.GetWindowThreadProcessId(hwnd)

    return f"HWND={hwnd} | PID={pid} | TITLE={title}"


print("FOREGROUND WINDOW DIAGNOSTIC")
print("Switch between Chrome and Command Prompt.")
print("Press CTRL+C to stop.\n")

last_state = None

try:
    while True:
        hwnd = win32gui.GetForegroundWindow()
        state = get_info(hwnd)

        if state != last_state:
            print(state)
            last_state = state

        time.sleep(0.25)

except KeyboardInterrupt:
    print("\nDiagnostic stopped.")
