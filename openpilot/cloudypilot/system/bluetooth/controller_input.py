"""Reads a Bluetooth game controller from evdev."""
import fcntl
import os
import struct
import time
from pathlib import Path

SYS_INPUT = Path("/sys/class/input")
DEV_INPUT = Path("/dev/input")
BUS_BLUETOOTH = 0x05
SCAN_PERIOD = 0.5  # seconds

EV_SYN, EV_KEY, EV_ABS = 0, 1, 3
SYN_DROPPED = 3
ABS_X, ABS_Y, ABS_Z, ABS_RX, ABS_RY, ABS_RZ, ABS_GAS, ABS_BRAKE = 0, 1, 2, 3, 4, 5, 9, 10
ABS_HAT0X, ABS_HAT0Y = 16, 17
ABS_COUNT = 0x40
KEY_COUNT = 0x300

INPUT_EVENT = struct.Struct("llHHi")
ABS_INFO = struct.Struct("6i")

# hid-generic numbers buttons in descriptor order; these are the Xbox controller's over Bluetooth LE
BUTTONS = {
  0x130: "A", 0x131: "B", 0x133: "X", 0x134: "Y", 0x136: "LB", 0x137: "RB",
  0x13A: "View", 0x13B: "Menu", 0x13C: "Xbox", 0x13D: "LS", 0x13E: "RS",
  158: "View", 167: "Share", 172: "Xbox",
}


def button_name(code: int) -> str:
  return BUTTONS.get(code, f"Button {code}")


def axis_roles(codes: set[int]) -> dict[str, int]:
  roles = {"left_x": ABS_X, "left_y": ABS_Y, "dpad_x": ABS_HAT0X, "dpad_y": ABS_HAT0Y}
  if ABS_GAS in codes or ABS_BRAKE in codes:
    roles |= {"right_x": ABS_Z, "right_y": ABS_RZ, "left_trigger": ABS_BRAKE, "right_trigger": ABS_GAS}
  else:
    roles |= {"right_x": ABS_RX, "right_y": ABS_RY, "left_trigger": ABS_Z, "right_trigger": ABS_RZ}
  return {role: code for role, code in roles.items() if code in codes}


def _ioctl_read(fd: int, number: int, size: int) -> bytes:
  return fcntl.ioctl(fd, (2 << 30) | (size << 16) | (ord("E") << 8) | number, bytes(size))


def _bits(raw: bytes) -> set[int]:
  return {i * 8 + bit for i, byte in enumerate(raw) for bit in range(8) if byte & (1 << bit)}


def find_controller() -> list[Path]:
  """Event nodes of the first Bluetooth input device; one controller can have several."""
  nodes: dict[str, list[Path]] = {}
  for node in sorted(SYS_INPUT.glob("event*")):
    try:
      if int((node / "device/id/bustype").read_text(), 16) == BUS_BLUETOOTH:
        nodes.setdefault((node / "device/uniq").read_text().strip(), []).append(DEV_INPUT / node.name)
    except (OSError, ValueError):
      continue
  return next(iter(nodes.values()), [])


class ControllerInput:
  def __init__(self):
    self._ranges: dict[int, dict[int, tuple[int, int]]] = {}  # fd -> axis -> minimum, maximum
    self._raw: dict[int, float] = {}
    self._roles: dict[str, int] = {}
    self._last_scan = float("-inf")
    self.buttons: set[int] = set()

  @property
  def connected(self) -> bool:
    return bool(self._ranges)

  def has_axis(self, role: str) -> bool:
    return role in self._roles

  def axis(self, role: str) -> float:
    """-1 to 1 for sticks and the D-pad, 0 to 1 for triggers; 0 when the controller lacks it."""
    value = self._raw.get(self._roles.get(role, -1))
    if value is None:
      return 0.0
    return value if role.endswith("trigger") else value * 2 - 1

  def update(self) -> bool:
    """Returns True when the controller reported anything."""
    if not self._ranges:
      now = time.monotonic()
      if now - self._last_scan < SCAN_PERIOD:
        return False
      self._last_scan = now
      self._open()
      return self.connected
    changed = False
    try:
      for fd in self._ranges:
        changed |= self._read(fd)
    except OSError:
      self.close()
      return True
    return changed

  def close(self):
    for fd in self._ranges:
      os.close(fd)
    self._ranges = {}
    self._raw = {}
    self._roles = {}
    self.buttons = set()

  def _open(self):
    try:
      for path in find_controller():
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        self._ranges[fd] = {}
        self._sync(fd)
    except OSError:
      # the node can appear before udev has set its permissions
      self.close()
      return
    self._roles = axis_roles(set(self._raw))
    for role in ("left_x", "left_y", "right_x", "right_y"):
      # the kernel reports 0, which is hard left or up on an unsigned stick, until the first report arrives
      if (code := self._roles.get(role)) is not None and self._raw[code] == 0.0:
        self._raw[code] = 0.5

  def _sync(self, fd: int):
    for code in _bits(_ioctl_read(fd, 0x20 + EV_ABS, ABS_COUNT // 8)):
      value, minimum, maximum, *_ = ABS_INFO.unpack(_ioctl_read(fd, 0x40 + code, ABS_INFO.size))
      if maximum > minimum:
        self._ranges[fd][code] = (minimum, maximum)
        self._set_axis(fd, code, value)
    supported = _bits(_ioctl_read(fd, 0x20 + EV_KEY, KEY_COUNT // 8))
    self.buttons = (self.buttons - supported) | _bits(_ioctl_read(fd, 0x18, KEY_COUNT // 8))

  def _set_axis(self, fd: int, code: int, value: int):
    if code in self._ranges[fd]:
      minimum, maximum = self._ranges[fd][code]
      self._raw[code] = min(max((value - minimum) / (maximum - minimum), 0.0), 1.0)

  def _read(self, fd: int) -> bool:
    changed = False
    while True:
      try:
        data = os.read(fd, INPUT_EVENT.size * 64)
      except BlockingIOError:
        return changed
      if not data:
        return changed
      for _, _, kind, code, value in INPUT_EVENT.iter_unpack(data):
        if kind == EV_ABS:
          self._set_axis(fd, code, value)
        elif kind == EV_KEY:
          (self.buttons.add if value else self.buttons.discard)(code)
        elif kind == EV_SYN and code == SYN_DROPPED:
          self._sync(fd)
        changed |= kind in (EV_ABS, EV_KEY)
