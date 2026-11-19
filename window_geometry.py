"""Read physical desktop geometry without changing process-wide DPI awareness."""

import ctypes
from ctypes import wintypes

import win32gui


def read_window_geometry(hwnd):
    """Return physical-pixel rectangles, or None for a vanished/minimized window.

    WGC may include non-client decorations. Consumers must match the frame size
    to a reported rectangle rather than assume that capture is client-only.
    """
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    set_context = user32.SetThreadDpiAwarenessContext
    set_context.argtypes = [ctypes.c_void_p]
    set_context.restype = ctypes.c_void_p
    previous = set_context(ctypes.c_void_p(-4))  # per-monitor aware v2
    if not previous:
        return None  # Mixing virtualized and physical coordinates is unsafe.
    try:
        if not win32gui.IsWindow(hwnd) or win32gui.IsIconic(hwnd):
            return None
        window = tuple(win32gui.GetWindowRect(hwnd))
        left, top, right, bottom = win32gui.GetClientRect(hwnd)
        origin = win32gui.ClientToScreen(hwnd, (left, top))
        end = win32gui.ClientToScreen(hwnd, (right, bottom))
        rect = wintypes.RECT()
        dwm = ctypes.WinDLL("dwmapi")
        query = dwm.DwmGetWindowAttribute
        query.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p,
                          wintypes.DWORD]
        query.restype = ctypes.c_long
        extended = None
        if query(hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect)) == 0:
            extended = (rect.left, rect.top, rect.right, rect.bottom)
        return {"hwnd": int(hwnd), "coordinate_space": "desktop_physical_pixels",
                "window_rect": window, "client_rect": (*origin, *end),
                "extended_frame_rect": extended}
    except win32gui.error:
        return None
    finally:
        set_context(previous)
