import ctypes
from ctypes import byref, c_ulong, c_ulonglong

import fenn

app = fenn.Plugin()
kernel32 = ctypes.windll.kernel32


class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", c_ulong), ("load", c_ulong)] + [
        (name, c_ulonglong) for name in
        ("total", "free", "total_page", "free_page", "total_virtual", "free_virtual", "extended")]


def cpu_times():
    idle, kernel, user = c_ulonglong(), c_ulonglong(), c_ulonglong()
    kernel32.GetSystemTimes(byref(idle), byref(kernel), byref(user))
    return idle.value, kernel.value + user.value  # kernel time includes idle


last = cpu_times()


def memory():
    status = MemoryStatus()
    status.length = ctypes.sizeof(status)
    kernel32.GlobalMemoryStatusEx(byref(status))
    return status


def draw(*_):
    global last
    if not app.taskbar:
        return
    now = cpu_times()
    idle, total = now[0] - last[0], now[1] - last[1]
    last = now
    cpu = max(0.0, min(1.0, 1 - idle / total)) if total else 0.0
    mem = memory()
    ram = mem.load / 100
    gb = 1024 ** 3
    # "text" is white on a dark theme and black on a light one.
    app.bar(
        [fenn.segment(f"{cpu * 100:.0f}%", icon="cpu", ring=round(cpu, 2), color="text"),
         fenn.segment(f"{mem.load}%", icon="memory", ring=round(ram, 2), color="text")],
        tooltip=f"CPU {cpu * 100:.0f}% · Memory {(mem.total - mem.free) / gb:.1f} of {mem.total / gb:.1f} GB")


app.on_message("hello")(draw)
app.on_message("taskbar")(draw)
app.every(2, draw)
app.run()
