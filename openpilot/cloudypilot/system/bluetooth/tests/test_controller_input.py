import os

from openpilot.cloudypilot.system.bluetooth import controller_input as ci
from openpilot.common.test import OpenpilotTestCase

XBOX_AXES = {ci.ABS_X, ci.ABS_Y, ci.ABS_Z, ci.ABS_RZ, ci.ABS_GAS, ci.ABS_BRAKE, ci.ABS_HAT0X, ci.ABS_HAT0Y}


def event(kind, code, value) -> bytes:
  return ci.INPUT_EVENT.pack(0, 0, kind, code, value)


class TestControllerInput(OpenpilotTestCase):
  def connect(self, mocker):
    read, self.write = os.pipe()
    os.set_blocking(read, False)
    mocker.patch.object(ci, "find_controller", return_value=["/dev/input/event9"])
    mocker.patch.object(ci.os, "open", return_value=read)

    def sync(self, fd):
      for code in XBOX_AXES:
        self._ranges[fd][code] = (-1, 1) if code >= ci.ABS_HAT0X else (0, 1023) if code >= ci.ABS_GAS else (0, 65535)
        self._set_axis(fd, code, 0)
    mocker.patch.object(ci.ControllerInput, "_sync", sync)
    controller = ci.ControllerInput()
    assert controller.update() and controller.connected
    return controller

  def test_sticks_rest_at_center_before_the_first_report(self, mocker):
    controller = self.connect(mocker)
    for role in ("left_x", "left_y", "right_x", "right_y", "left_trigger", "right_trigger", "dpad_x", "dpad_y"):
      assert controller.axis(role) == 0.0, role

  def test_events(self, mocker):
    controller = self.connect(mocker)
    os.write(self.write, event(ci.EV_ABS, ci.ABS_X, 65535) + event(ci.EV_ABS, ci.ABS_BRAKE, 1023) + event(ci.EV_KEY, 0x130, 1))
    assert controller.update()
    assert controller.axis("left_x") == 1.0 and controller.axis("left_trigger") == 1.0 and controller.axis("right_trigger") == 0.0
    assert [ci.button_name(code) for code in controller.buttons] == ["A"]
    os.write(self.write, event(ci.EV_KEY, 0x130, 0))
    assert controller.update() and not controller.buttons
    assert not controller.update()

  def test_unplugged(self, mocker):
    controller = self.connect(mocker)
    mocker.patch.object(ci.os, "read", side_effect=OSError(19, "No such device"))
    assert controller.update() and not controller.connected and controller.axis("left_x") == 0.0

  def test_axis_roles_without_gas_and_brake(self):
    roles = ci.axis_roles({ci.ABS_X, ci.ABS_Y, ci.ABS_Z, ci.ABS_RX, ci.ABS_RY, ci.ABS_RZ})
    assert roles["right_x"] == ci.ABS_RX and roles["left_trigger"] == ci.ABS_Z
