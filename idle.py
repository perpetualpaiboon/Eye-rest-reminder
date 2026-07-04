"""Measures how long the user has been idle by querying the Windows API."""

import ctypes


class _LASTINPUTINFO(ctypes.Structure):
    """Windows structure that stores the tick count of the last user input event."""
    _fields_ = [
        ("cbSize", ctypes.c_uint),
        ("dwTime", ctypes.c_uint)
    ]


def get_idle_seconds():
    """Return the number of seconds since the last keyboard or mouse input."""
    info = _LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(_LASTINPUTINFO)

    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
        return 0.0

    tick_count = ctypes.windll.kernel32.GetTickCount64()
    return (tick_count - info.dwTime) / 1000.0
