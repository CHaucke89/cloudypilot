from types import SimpleNamespace
from typing import cast

from openpilot.cereal import messaging
from openpilot.cloudypilot.system.bluetooth.controller_input import ControllerInput
from openpilot.cloudypilot.system.bluetooth.joystick import DEADZONE, joystick_axes, shape
from openpilot.common.test import OpenpilotTestCase


class FakeController:
  def __init__(self, connected=True, **axes):
    self.connected = connected
    self.axes = axes

  def has_axis(self, role):
    return role in self.axes

  def axis(self, role):
    return self.axes.get(role, 0.0)

  def close(self):
    self.connected = False


def axes_of(controller: FakeController) -> list[float] | None:
  return joystick_axes(cast(ControllerInput, controller))


class TestJoystick(OpenpilotTestCase):
  def test_mapping(self):
    assert axes_of(FakeController(left_x=0.0)) == [0.0, 0.0]
    assert axes_of(FakeController(left_x=-1.0)) == [0.0, 1.0]
    assert axes_of(FakeController(left_x=1.0, right_trigger=1.0)) == [1.0, -1.0]
    assert axes_of(FakeController(left_x=0.0, left_trigger=1.0)) == [-1.0, 0.0]
    assert axes_of(FakeController(left_x=0.0, left_trigger=1.0, right_trigger=1.0)) == [0.0, 0.0]

  def test_no_output_without_a_stick(self):
    assert axes_of(FakeController(connected=False)) is None
    keys_only = FakeController()
    assert axes_of(keys_only) is None and not keys_only.connected

  def test_shape(self):
    assert shape(DEADZONE) == shape(-DEADZONE) == 0.0
    assert 0.0 < shape(DEADZONE + 0.01) < 0.01
    values = [shape(i / 50 - 1) for i in range(101)]
    assert values == sorted(values) and values[0] == -1.0 and values[-1] == 1.0


class TestJoystickAlert(OpenpilotTestCase):
  def alert(self, enabled, lat_active):
    from openpilot.selfdrive.selfdrived.events import joystick_alert
    CC = SimpleNamespace(enabled=enabled, latActive=lat_active, actuators=SimpleNamespace(accel=0.0, torque=0.5))
    return joystick_alert(None, None, cast(messaging.SubMaster, {"carControl": CC}), True, 0, None)

  def test_released_steering_is_announced(self):
    assert "Steering Off" in self.alert(True, False).alert_text_2
    assert "Steer: 50%" in self.alert(True, True).alert_text_2
    # selfdrived enables one frame before joystickd does
    assert "Steering Off" not in self.alert(False, False).alert_text_2
