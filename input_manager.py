
import ctypes
import sys

if sys.platform != "win32":
    raise OSError("Precision AI input requires Windows.")

import vgamepad as vg


# ============================================================
# Windows SendInput definitions
# ============================================================

ULONG_PTR = ctypes.c_size_t

INPUT_MOUSE = 0
INPUT_KEYBOARD = 1

MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_MIDDLEDOWN = 0x0020
MOUSEEVENTF_MIDDLEUP = 0x0040

KEYEVENTF_KEYUP = 0x0002


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.c_ulong),
        ("wParamL", ctypes.c_ushort),
        ("wParamH", ctypes.c_ushort),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("union", INPUT_UNION),
    ]


_user32 = ctypes.WinDLL("user32", use_last_error=True)
_send_input = _user32.SendInput

_send_input.argtypes = (
    ctypes.c_uint,
    ctypes.POINTER(INPUT),
    ctypes.c_int,
)
_send_input.restype = ctypes.c_uint


def _send(event_type, event_data):
    event = INPUT()
    event.type = event_type

    if event_type == INPUT_MOUSE:
        event.union.mi = event_data
    elif event_type == INPUT_KEYBOARD:
        event.union.ki = event_data

    sent = _send_input(
        1,
        ctypes.byref(event),
        ctypes.sizeof(INPUT),
    )

    if sent != 1:
        raise ctypes.WinError(ctypes.get_last_error())


# ============================================================
# Backend 1: Windows keyboard and mouse
# ============================================================

class SendInputBackend:

    name = "sendinput"

    capabilities = frozenset({
        "mouse_move",
        "mouse_button",
        "key",
    })

    MOUSE_BUTTONS = {
        "left": (MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP),
        "right": (MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP),
        "middle": (MOUSEEVENTF_MIDDLEDOWN, MOUSEEVENTF_MIDDLEUP),
    }

    def __init__(self):
        self._held_keys = set()
        self._held_mouse_buttons = set()
        self._closed = False

    def _ensure_open(self):
        if self._closed:
            raise RuntimeError("SendInput backend is closed.")

    def move_mouse(self, dx, dy):
        self._ensure_open()

        data = MOUSEINPUT(
            int(dx), int(dy), 0,
            MOUSEEVENTF_MOVE, 0, 0
        )
        _send(INPUT_MOUSE, data)

    def mouse_button(self, button, pressed):
        self._ensure_open()

        button = button.lower()

        if button not in self.MOUSE_BUTTONS:
            raise ValueError(f"Unsupported mouse button: {button}")

        down, up = self.MOUSE_BUTTONS[button]
        flag = down if pressed else up

        data = MOUSEINPUT(0, 0, 0, flag, 0, 0)
        _send(INPUT_MOUSE, data)

        if pressed:
            self._held_mouse_buttons.add(button)
        else:
            self._held_mouse_buttons.discard(button)

    def key(self, virtual_key, pressed):
        self._ensure_open()

        virtual_key = int(virtual_key)

        if not 0 <= virtual_key <= 0xFF:
            raise ValueError("Virtual key must be between 0 and 255.")

        data = KEYBDINPUT(
            virtual_key,
            0,
            0 if pressed else KEYEVENTF_KEYUP,
            0,
            0,
        )
        _send(INPUT_KEYBOARD, data)

        if pressed:
            self._held_keys.add(virtual_key)
        else:
            self._held_keys.discard(virtual_key)

    def release_all(self):
        if self._closed:
            return

        errors = []

        for key in list(self._held_keys):
            try:
                self.key(key, False)
            except Exception as exc:
                errors.append(exc)

        for button in list(self._held_mouse_buttons):
            try:
                self.mouse_button(button, False)
            except Exception as exc:
                errors.append(exc)

        if errors:
            raise RuntimeError(
                f"Failed to release {len(errors)} held input(s)."
            ) from errors[0]

    def close(self):
        if self._closed:
            return

        try:
            self.release_all()
        finally:
            self._closed = True


# ============================================================
# Backend 2: ViGEmBus virtual Xbox 360 controller
# ============================================================

class ViGEmBackend:

    name = "vigem"

    capabilities = frozenset({
        "left_stick",
        "right_stick",
        "trigger",
        "controller_button",
    })

    BUTTONS = {
        "A": vg.XUSB_BUTTON.XUSB_GAMEPAD_A,
        "B": vg.XUSB_BUTTON.XUSB_GAMEPAD_B,
        "X": vg.XUSB_BUTTON.XUSB_GAMEPAD_X,
        "Y": vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,
        "LB": vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,
        "RB": vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,
        "BACK": vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,
        "START": vg.XUSB_BUTTON.XUSB_GAMEPAD_START,
        "LS": vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB,
        "RS": vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB,
        "DPAD_UP": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP,
        "DPAD_DOWN": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN,
        "DPAD_LEFT": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT,
        "DPAD_RIGHT": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT,
    }

    def __init__(self):
        self.pad = vg.VX360Gamepad()
        self._closed = False

    def _ensure_open(self):
        if self._closed or self.pad is None:
            raise RuntimeError("ViGEm backend is closed.")

    @staticmethod
    def _axis_value(value):
        value = max(-1.0, min(1.0, float(value)))
        return (
            round(value * 32767)
            if value >= 0
            else round(value * 32768)
        )

    @staticmethod
    def _trigger_value(value):
        value = max(0.0, min(1.0, float(value)))
        return round(value * 255)

    def set_left_stick(self, x, y):
        self._ensure_open()
        self.pad.left_joystick(
            x_value=self._axis_value(x),
            y_value=self._axis_value(y),
        )
        self.pad.update()

    def set_right_stick(self, x, y):
        self._ensure_open()
        self.pad.right_joystick(
            x_value=self._axis_value(x),
            y_value=self._axis_value(y),
        )
        self.pad.update()

    def set_trigger(self, trigger, value):
        self._ensure_open()
        converted = self._trigger_value(value)

        if trigger == "left":
            self.pad.left_trigger(value=converted)
        elif trigger == "right":
            self.pad.right_trigger(value=converted)
        else:
            raise ValueError(f"Unsupported trigger: {trigger}")

        self.pad.update()

    def button(self, name, pressed):
        self._ensure_open()
        name = name.upper()

        if name not in self.BUTTONS:
            raise ValueError(f"Unsupported controller button: {name}")

        selected = self.BUTTONS[name]

        if pressed:
            self.pad.press_button(button=selected)
        else:
            self.pad.release_button(button=selected)

        self.pad.update()

    def reset(self):
        self._ensure_open()
        self.pad.reset()
        self.pad.update()

    def release_all(self):
        self.reset()

    def close(self):
        if self._closed:
            return

        try:
            self.reset()
        finally:
            self.pad = None
            self._closed = True


# ============================================================
# Unified Input Manager
# ============================================================

class InputManager:

    BACKENDS = {
        "sendinput": SendInputBackend,
        "vigem": ViGEmBackend,
    }

    def __init__(self, backend="sendinput"):
        self.backend = None
        self.select_backend(backend)

    @property
    def active_backend(self):
        if self.backend is None:
            return None
        return self.backend.name

    @property
    def capabilities(self):
        if self.backend is None:
            return frozenset()
        return self.backend.capabilities

    def supports(self, operation):
        return operation in self.capabilities

    def _require(self, operation):
        if self.backend is None:
            raise RuntimeError("No input backend is selected.")

        if not self.supports(operation):
            raise NotImplementedError(
                f"Backend '{self.active_backend}' "
                f"does not support '{operation}'."
            )

    def select_backend(self, name):
        name = name.lower()

        if name not in self.BACKENDS:
            raise ValueError(
                f"Unknown backend '{name}'. "
                f"Available: {', '.join(self.BACKENDS)}"
            )

        if self.backend is not None:
            self.backend.close()
            self.backend = None

        self.backend = self.BACKENDS[name]()

    # Keyboard and mouse operations

    def move_mouse(self, dx, dy):
        self._require("mouse_move")
        self.backend.move_mouse(dx, dy)

    def mouse_button(self, button, pressed):
        self._require("mouse_button")
        self.backend.mouse_button(button, pressed)

    def key(self, virtual_key, pressed):
        self._require("key")
        self.backend.key(virtual_key, pressed)

    # Controller operations

    def set_left_stick(self, x, y):
        self._require("left_stick")
        self.backend.set_left_stick(x, y)

    def set_right_stick(self, x, y):
        self._require("right_stick")
        self.backend.set_right_stick(x, y)

    def set_trigger(self, trigger, value):
        self._require("trigger")
        self.backend.set_trigger(trigger, value)

    def controller_button(self, name, pressed):
        self._require("controller_button")
        self.backend.button(name, pressed)

    # Safety and lifecycle

    def release_all(self):
        if self.backend is not None:
            self.backend.release_all()

    def close(self):
        if self.backend is not None:
            self.backend.close()
            self.backend = None
