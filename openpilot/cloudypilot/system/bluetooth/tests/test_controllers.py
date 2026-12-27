from jeepney import HeaderFields, Message, new_error, new_method_return

from openpilot.cloudypilot.system.bluetooth import controllers as ctl
from openpilot.common.test import OpenpilotTestCase
from openpilot.sunnypilot.system.ble import bluetooth_manager as bm
from openpilot.sunnypilot.system.ble.tests.test_bluetooth_manager import ADAPTER, FakeBus, FakeParams

ADDRESS = "AA:BB:CC:00:11:22"
PAD = ADAPTER + "/dev_AA_BB_CC_00_11_22"
PHONE = ADAPTER + "/dev_4A_3B_2C_1D_0E_0F"
SAVED = [{"address": ADDRESS, "name": "Xbox Wireless Controller"}]


class FakeBluez(FakeBus):
  """Adds discovery, per-device properties and a Pair call that stays unanswered until finish_pair()."""

  def __init__(self):
    super().__init__()
    self.devices: dict[str, dict] = {}
    self.pair_msg: Message | None = None
    self.advertised_while_pairable = False

  def send(self, msg, serial=None):
    fields = msg.header.fields
    member, path = fields.get(HeaderFields.member), fields.get(HeaderFields.path)
    if member == "Pair":
      msg.header.serial = serial
      self.sent.append(msg)
      self.pair_msg = msg
      return
    if member == "Set" and path in self.devices:
      self.devices[path][msg.body[1]] = msg.body[2][1]
      adapter_props, self.props = self.props, {}
      super().send(msg, serial)
      self.props = adapter_props
    else:
      super().send(msg, serial)
    if member == "Disconnect":
      self.devices[path]["Connected"] = False
    self.advertised_while_pairable |= bool(self.props["Pairable"] and self.props["Powered"] and self.registered)

  def finish_pair(self, ok=True):
    if ok:
      self.devices[PAD] |= {"Paired": True, "Connected": True}
    self.inbox.append(new_method_return(self.pair_msg) if ok else new_error(self.pair_msg, "org.bluez.Error.AuthenticationFailed"))


class TestControllers(OpenpilotTestCase):
  def start(self, mocker, saved=None, phone=False):
    self.bus = FakeBluez()
    self.params = FakeParams({"BluetoothAllowed": True, "IsOffroad": True, ctl.CONTROLLERS_KEY: saved or []}, self.bus)
    mocker.patch.object(bm, "Params", return_value=self.params)
    mocker.patch.object(bm, "CALL_TIMEOUT", 0.01)
    self.clock = mocker.patch.object(ctl.time, "monotonic", return_value=100.0)
    self.host = ctl.ControllerHost(self.params)
    self.manager = bm.BluetoothManager(mocker.MagicMock(), has_active_session=lambda: phone, controllers=self.host)
    self.manager._conn = self.bus
    self.seq = 0

  def request(self, action, address=None):
    self.seq += 1
    ctl.write_request(self.params, action, address, seq=self.seq)

  def spin(self, count=1):
    """What Daemon.step() and BluetoothManager.run() do each second, without the phone side."""
    for _ in range(count):
      now = self.clock.return_value = self.clock.return_value + 1.0
      self.host.step(now, self.params.get_bool("BluetoothAllowed"))
      self.manager.set_enabled(True)
      self.manager._reconcile()
      while self.bus.inbox:
        self.manager._dispatch(self.bus.inbox.popleft())
    self.host.publish()
    return self.params.get(ctl.STATE_KEY)

  def scan(self):
    self.request("open")
    self.spin()
    self.request("scan")
    self.spin()
    self.bus.devices[PAD] = {"Connected": False, "Paired": False, "Icon": "input-gaming", "Alias": "Xbox Wireless Controller", "RSSI": 40}
    return self.spin()

  def test_scan_lists_controllers_only(self, mocker):
    self.start(mocker)
    self.bus.devices[PHONE] = {"Connected": False, "Paired": False, "Icon": "phone", "Alias": "Phone", "RSSI": 40}
    state = self.scan()
    assert state["found"] == SAVED and state["scanning"] and "StartDiscovery" in self.bus.calls()
    state = self.spin(int(ctl.SCAN_SECONDS) + 1)
    assert not state["scanning"] and state["found"] == [] and self.bus.calls().count("StopDiscovery") == 1

  def test_pair_never_advertises_while_bondable(self, mocker):
    self.start(mocker, phone=True)
    self.scan()
    self.bus.devices[PHONE] = {"Connected": True, "Paired": False}
    self.request("pair", ADDRESS)
    self.spin(3)
    assert self.bus.pair_msg is not None and self.bus.props["Pairable"]
    assert not self.bus.registered and not self.bus.devices[PHONE]["Connected"]
    assert "StopDiscovery" in self.bus.calls()

    self.bus.finish_pair()
    state = self.spin(3)
    assert self.params.get(ctl.CONTROLLERS_KEY) == SAVED
    assert state["connected"] == [ADDRESS] and state["pairing"] == "" and state["error"] == ""
    assert self.manager.ready and not self.bus.props["Pairable"] and self.bus.devices[PAD]["Connected"]
    assert not self.bus.advertised_while_pairable

  def test_failed_and_unanswered_pairing_are_cleaned_up(self, mocker):
    for answered in (True, False):
      self.start(mocker)
      self.scan()
      self.request("pair", ADDRESS)
      self.spin(3)
      if answered:
        self.bus.finish_pair(ok=False)
        state = self.spin(3)
      else:
        state = self.spin(int(ctl.PAIR_SECONDS) + 3)
      assert state["error"] == "failed" and not self.host.pairing
      assert PAD not in self.bus.devices and not self.params.get(ctl.CONTROLLERS_KEY)
      assert self.manager.ready and not self.bus.props["Pairable"] and not self.bus.advertised_while_pairable

  def test_saved_controller_is_blocked_outside_a_session(self, mocker):
    self.start(mocker, SAVED)
    self.bus.devices[PAD] = {"Connected": True, "Paired": True, "Blocked": False}
    self.spin(2)
    assert self.bus.devices[PAD]["Blocked"] and not self.bus.devices[PAD]["Connected"]
    self.request("open")
    self.spin()
    assert not self.bus.devices[PAD]["Blocked"]

  def test_going_onroad_ends_the_session(self, mocker):
    self.start(mocker, SAVED)
    self.bus.devices[PAD] = {"Connected": True, "Paired": True, "Blocked": False}
    self.request("open")
    assert self.spin(2)["connected"] == [ADDRESS]
    self.params.data["IsOffroad"] = False
    state = self.spin()
    assert not state["active"] and self.bus.devices[PAD]["Blocked"] and not self.bus.devices[PAD]["Connected"]
    self.request("open")
    assert not self.spin()["active"] and self.bus.devices[PAD]["Blocked"]

  def test_joystick_mode_keeps_a_saved_controller_onroad(self, mocker):
    self.start(mocker, SAVED)
    self.bus.devices[PAD] = {"Connected": True, "Paired": True, "Blocked": True}
    self.params.data |= {"JoystickDebugMode": True, "IsOffroad": False}
    assert ctl.session_wanted(self.params)
    state = self.spin(2)
    assert self.host.wanted and not state["active"]
    assert not self.bus.devices[PAD]["Blocked"] and self.bus.devices[PAD]["Connected"]
    self.request("scan")
    assert not self.spin(2)["scanning"] and "StartDiscovery" not in self.bus.calls()

    self.params.data["JoystickDebugMode"] = False
    self.spin()
    assert not self.host.wanted and self.bus.devices[PAD]["Blocked"] and not self.bus.devices[PAD]["Connected"]

  def test_joystick_mode_needs_bluetooth_and_a_saved_controller(self, mocker):
    self.start(mocker)
    self.params.data["JoystickDebugMode"] = True
    self.spin()
    assert not self.host.wanted and not ctl.session_wanted(self.params)
    self.start(mocker, SAVED)
    self.bus.devices[PAD] = {"Connected": True, "Paired": True, "Blocked": False}
    self.params.data |= {"JoystickDebugMode": True, "BluetoothAllowed": False}
    self.spin()
    assert not self.host.wanted and self.bus.devices[PAD]["Blocked"]

  def test_going_onroad_cancels_pairing(self, mocker):
    self.start(mocker)
    self.scan()
    self.request("pair", ADDRESS)
    self.spin(3)
    self.params.data["IsOffroad"] = False
    self.spin(2)
    assert not self.host.pairing and PAD not in self.bus.devices and not self.bus.props["Pairable"]

  def test_idle_rule_leaves_controllers_connected(self, mocker):
    self.start(mocker, SAVED)
    self.bus.devices[PAD] = {"Connected": True, "Paired": True, "Blocked": False}
    self.bus.devices[PHONE] = {"Connected": False, "Paired": False}
    for _ in range(4):
      self.request("open")
      self.spin(1)
    self.bus.devices[PHONE]["Connected"] = True
    self.manager._reconcile()
    self.clock.return_value += 16.0
    self.manager._reconcile()
    assert self.bus.devices[PAD]["Connected"] and not self.bus.devices[PHONE]["Connected"]

  def test_forget(self, mocker):
    self.start(mocker, SAVED)
    self.bus.devices[PAD] = {"Connected": True, "Paired": True, "Blocked": False}
    self.request("open")
    self.spin()
    self.request("forget", ADDRESS)
    self.spin()
    assert PAD not in self.bus.devices and self.params.get(ctl.CONTROLLERS_KEY) == []

  def test_session_ends_when_the_screen_dies(self, mocker):
    self.start(mocker)
    self.request("open")
    assert self.spin()["active"]
    assert ctl.session_wanted(self.params)
    assert not self.spin(int(ctl.SESSION_SECONDS) + 1)["active"]
    assert not ctl.session_wanted(self.params)

  def test_scan_restarts_after_the_radio_was_off(self, mocker):
    self.start(mocker)
    self.scan()
    self.host.step(200.0, False)
    self.manager.set_enabled(False)
    self.manager._reconcile()
    self.bus.adapter = True
    self.bus.sent.clear()
    self.request("open")
    self.spin(2)
    self.request("scan")
    assert self.spin(2)["scanning"] and "StartDiscovery" in self.bus.calls()

  def test_resent_request_is_ignored(self, mocker):
    self.start(mocker, SAVED)
    self.request("forget", ADDRESS)
    self.spin()
    self.params.data[ctl.CONTROLLERS_KEY] = SAVED
    self.host._saved = SAVED
    ctl.write_request(self.params, "forget", ADDRESS, seq=self.seq)
    self.spin()
    assert self.host.owns(PAD) and self.params.get(ctl.REQUEST_KEY) is None

  def test_controller_filter(self):
    def device(**props):
      return {ctl.DEVICE_IFACE: {name: ("v", value) for name, value in props.items()}}
    assert ctl.is_controller(device(Icon="input-gaming"))
    assert ctl.is_controller(device(Appearance=0x03C4))
    assert ctl.is_controller(device(UUIDs=[ctl.HID_UUID]))
    assert ctl.is_controller(device(Alias="Xbox Wireless Controller"))
    assert not ctl.is_controller(device(Appearance=0x03C1, UUIDs=[ctl.HID_UUID]))
    assert not ctl.is_controller(device(Alias="Phone"))
