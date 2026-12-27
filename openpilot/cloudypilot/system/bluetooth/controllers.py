"""Pairs Bluetooth LE game controllers, for the parked input test and Joystick Debug Mode."""
import time
from dataclasses import dataclass

from jeepney import DBusAddress, HeaderFields, MessageType, new_method_call
from jeepney.wrappers import Properties

from openpilot.common.swaglog import cloudlog

BLUEZ = "org.bluez"
ADAPTER_IFACE = "org.bluez.Adapter1"
DEVICE_IFACE = "org.bluez.Device1"
ADVERTISING_MANAGER_IFACE = "org.bluez.LEAdvertisingManager1"

# the SunnylinkLocal prefix keeps sunnylink from reading or writing these remotely
REQUEST_KEY = "SunnylinkLocalControllerRequest"
STATE_KEY = "SunnylinkLocalControllerState"
CONTROLLERS_KEY = "SunnylinkLocalControllers"

ACTIONS = ("open", "scan", "pair", "forget", "close")
SESSION_SECONDS = 90.0  # the screen sends "open" again well before this: only a dead UI lets it run out
SCAN_SECONDS = 60.0
PAIR_SECONDS = 30.0
MAX_CONTROLLERS = 4

HID_UUID = "00001812-0000-1000-8000-00805f9b34fb"
GAMING_APPEARANCES = (0x03C3, 0x03C4)  # joystick, gamepad


def load(params) -> list[dict]:
  controllers = params.get(CONTROLLERS_KEY)
  return controllers if isinstance(controllers, list) else []


def read_state(params) -> dict:
  state = params.get(STATE_KEY)
  return state if isinstance(state, dict) else {}


def write_request(params, action: str, address: str | None = None, seq: int | None = None) -> int:
  if action not in ACTIONS:
    raise ValueError(action)
  request = {"seq": time.monotonic_ns() if seq is None else seq, "action": action}
  if address is not None:
    request["address"] = address
  params.put(REQUEST_KEY, request)
  return request["seq"]


def joystick_wanted(params) -> bool:
  return params.get_bool("JoystickDebugMode") and bool(load(params))


def session_wanted(params) -> bool:
  return params.get(REQUEST_KEY) is not None or bool(read_state(params).get("active")) or joystick_wanted(params)


def device_address(path: str) -> str:
  return path.rpartition("/dev_")[2].replace("_", ":")


def _prop(ifaces: dict, iface: str, name: str, default=None):
  return ifaces.get(iface, {}).get(name, (None, default))[1]


def _name(ifaces: dict) -> str:
  name = _prop(ifaces, DEVICE_IFACE, "Alias") or _prop(ifaces, DEVICE_IFACE, "Name") or ""
  return "".join(c for c in name if c.isprintable()).strip()[:60] or "Controller"


def is_controller(ifaces: dict) -> bool:
  if _prop(ifaces, DEVICE_IFACE, "Icon") == "input-gaming":
    return True
  appearance = _prop(ifaces, DEVICE_IFACE, "Appearance")
  if appearance is not None:
    return appearance in GAMING_APPEARANCES
  return HID_UUID in _prop(ifaces, DEVICE_IFACE, "UUIDs", []) or _name(ifaces).lower().startswith("xbox")


@dataclass
class Pairing:
  address: str
  name: str
  deadline: float
  serial: int | None = None  # of the Pair call, once sent
  result: bool | None = None


class ControllerHost:
  """Lives on the BluetoothManager thread. A saved controller stays blocked in BlueZ unless it is wanted."""

  def __init__(self, params):
    self._params = params
    self._saved = load(params)
    self._seq = 0
    self._error = ""
    self._deadline: float | None = None
    self._joystick = False
    self._scan_wanted = False
    self._scan_until: float | None = None
    self._pairing: Pairing | None = None
    self._forget: set[str] = set()
    self._found: list[dict] = []
    self._connected: list[str] = []
    self._ready = False
    self._written: dict | None = None

  @property
  def active(self) -> bool:
    return self._deadline is not None

  @property
  def wanted(self) -> bool:
    return self.active or self._joystick

  @property
  def pairing(self) -> bool:
    return self._pairing is not None

  def owns(self, path: str) -> bool:
    return any(c["address"] == device_address(path) for c in self._saved)

  # *** requests ***

  def step(self, now: float, allowed: bool):
    request = self._params.get(REQUEST_KEY)
    self._joystick = allowed and joystick_wanted(self._params)
    # scanning and pairing take the radio from connected phones, so they stay offroad
    allowed = allowed and self._params.get_bool("IsOffroad")
    if isinstance(request, dict) and request.get("seq") != self._seq:
      self._seq = request.get("seq", 0)
      if request.get("action") == "close" or not allowed:
        self._close()
      else:
        self._deadline = now + SESSION_SECONDS
        self._handle(request.get("action"), request.get("address"), now)
    if self._deadline is not None and (not allowed or now >= self._deadline):
      self._close()

    self.publish()
    # the process gate reads the request, then the state: drop the request only once the state is on disk
    if request is not None:
      self._params.remove(REQUEST_KEY)

  def _handle(self, action: str | None, address: str | None, now: float):
    if action == "scan" and self._pairing is None:
      self._error = ""
      self._scan_wanted = True
    elif action == "pair" and self._pairing is None:
      device = next((d for d in self._found if d["address"] == address), None)
      if device is None:
        self._error = "not_found"
      elif len(self._saved) >= MAX_CONTROLLERS:
        self._error = "limit"
      else:
        self._error = ""
        self._scan_wanted = False
        self._forget.discard(device["address"])
        self._pairing = Pairing(device["address"], device["name"], now + PAIR_SECONDS)
    elif action == "forget" and address is not None and any(c["address"] == address for c in self._saved):
      self._save([c for c in self._saved if c["address"] != address])
      self._forget.add(address)

  def _save(self, controllers: list[dict]):
    self._saved = controllers
    self._params.put(CONTROLLERS_KEY, controllers, block=True)

  def _close(self):
    self._deadline = None
    self._scan_wanted = False
    self._ready = False
    if self._pairing is not None:
      self._abort_pairing("")
    self._error = ""

  def _abort_pairing(self, error: str):
    assert self._pairing is not None
    # RemoveDevice also cancels a Pair call that is still running
    self._forget.add(self._pairing.address)
    self._pairing = None
    self._error = error

  def publish(self):
    state = {
      "seq": self._seq,
      "active": self.active,
      "ready": self.active and self._ready,
      "scanning": self._scan_wanted,
      "pairing": self._pairing.name if self._pairing is not None else "",
      "found": self._found if self._scan_wanted else [],
      "connected": self._connected if self.active else [],
      "error": self._error,
    }
    if state != self._written:
      self._params.put(STATE_KEY, state, block=True)
      self._written = state

  def shutdown(self):
    self._close()
    self._joystick = False
    self.publish()

  # *** BlueZ ***

  def on_radio_lost(self):
    # discovery and a running Pair call end with the adapter's power or with the D-Bus connection that started them
    self._scan_until = None
    self._ready = False
    self._connected = []
    if self._pairing is not None:
      self._abort_pairing("failed")

  def on_reply(self, msg) -> bool:
    if self._pairing is None or self._pairing.serial is None or msg.header.fields.get(HeaderFields.reply_serial) != self._pairing.serial:
      return False
    self._pairing.result = msg.header.message_type == MessageType.method_return
    if not self._pairing.result:
      cloudlog.warning(f"bluetooth: controller pairing failed: {msg.header.fields.get(HeaderFields.error_name)}")
    return True

  def reconcile(self, bt, adapter: str | None, objects: dict, now: float) -> bool:
    """Returns True while pairing needs the adapter to itself, with nothing advertised."""
    self._ready = adapter is not None and (bt.ready or self.pairing)
    if adapter is None:
      self.on_radio_lost()
      return False

    devices = {device_address(path): path for path, ifaces in objects.items() if DEVICE_IFACE in ifaces}
    adapter_address = DBusAddress(adapter, BLUEZ, ADAPTER_IFACE)

    for address in list(self._forget):
      path = devices.pop(address, None)
      if path is None or bt.call(new_method_call(adapter_address, "RemoveDevice", "o", (path,))) is not None:
        self._forget.discard(address)
        objects.pop(path, None)

    for controller in self._saved:
      if (path := devices.get(controller["address"])) is not None:
        self._set_blocked(bt, path, objects[path], not self.wanted)
    self._connected = [c["address"] for c in self._saved
                       if c["address"] in devices and _prop(objects[devices[c["address"]]], DEVICE_IFACE, "Connected")]

    self._scan(bt, adapter_address, objects, now)
    if self._pairing is None:
      return False
    self._pair(bt, adapter, objects, devices, now)
    return True

  def _set_blocked(self, bt, path: str, ifaces: dict, blocked: bool):
    device = DBusAddress(path, BLUEZ, DEVICE_IFACE)
    if _prop(ifaces, DEVICE_IFACE, "Blocked", False) != blocked:
      bt.call(Properties(device).set("Blocked", "b", blocked))
    if blocked and _prop(ifaces, DEVICE_IFACE, "Connected"):
      bt.call(new_method_call(device, "Disconnect"))

  def _scan(self, bt, adapter_address: DBusAddress, objects: dict, now: float):
    if self._scan_until is not None and (not self._scan_wanted or now >= self._scan_until):
      bt.call(new_method_call(adapter_address, "StopDiscovery"))
      self._scan_until = None
      self._scan_wanted = False
    elif self._scan_wanted and self._scan_until is None and bt.ready:
      bt.call(new_method_call(adapter_address, "SetDiscoveryFilter", "a{sv}", ({"Transport": ("s", "le")},)))
      if bt.call(new_method_call(adapter_address, "StartDiscovery")) is not None:
        self._scan_until = now + SCAN_SECONDS

    if self._scan_until is not None:
      # BlueZ keeps RSSI only while a device is being heard
      found = [{"address": device_address(path), "name": _name(ifaces)} for path, ifaces in objects.items()
               if _prop(ifaces, DEVICE_IFACE, "RSSI") is not None and is_controller(ifaces) and not self.owns(path)]
      self._found = sorted(found, key=lambda d: (d["name"], d["address"]))
    elif not self._scan_wanted and self._pairing is None:
      self._found = []

  def _pair(self, bt, adapter: str, objects: dict, devices: dict[str, str], now: float):
    pairing = self._pairing
    assert pairing is not None
    path = devices.get(pairing.address)
    if pairing.result:
      cloudlog.info("bluetooth: controller paired")
      if path is not None:
        bt.call(Properties(DBusAddress(path, BLUEZ, DEVICE_IFACE)).set("Trusted", "b", True))
      self._save([c for c in self._saved if c["address"] != pairing.address] + [{"address": pairing.address, "name": pairing.name}])
      self._pairing = None
    elif pairing.result is False or path is None or now >= pairing.deadline:
      self._abort_pairing("failed")
    elif pairing.serial is None:
      others = [p for p, ifaces in objects.items() if _prop(ifaces, DEVICE_IFACE, "Connected") and p != path and not self.owns(p)]
      advertising = _prop(objects[adapter], ADVERTISING_MANAGER_IFACE, "ActiveInstances", 0) > 0
      if bt.ready or advertising or others:
        # bondable only on a later pass, once BlueZ reports that no phone can reach the adapter
        bt.release(adapter)
        for other in others:
          bt.call(new_method_call(DBusAddress(other, BLUEZ, DEVICE_IFACE), "Disconnect"))
        return
      # the manager's next setup turns Pairable off before it advertises again
      if bt.call(Properties(DBusAddress(adapter, BLUEZ, ADAPTER_IFACE)).set("Pairable", "b", True)) is None:
        self._abort_pairing("failed")
        return
      pairing.serial = bt.start_call(new_method_call(DBusAddress(path, BLUEZ, DEVICE_IFACE), "Pair"))
