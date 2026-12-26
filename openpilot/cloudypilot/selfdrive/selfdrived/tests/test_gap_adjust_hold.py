from types import SimpleNamespace
from unittest import mock

from opendbc.car.structs import car
from openpilot.common.parameterized import parameterized
from openpilot.common.realtime import DT_CTRL
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.selfdrived.selfdrived import SelfdriveD

ButtonType = car.CarState.ButtonEvent.Type


class TestGapAdjustHold(OpenpilotTestCase):
  def _hold(self, seconds: float, enabled: bool = False, mads_active: bool = False):
    sd = mock.MagicMock(gap_adjust_cruise_timer=0, enabled=enabled)
    sd.mads.active = mads_active
    press = [car.CarState.ButtonEvent(type=ButtonType.gapAdjustCruise, pressed=True)]
    for frame in range(int(seconds / DT_CTRL)):
      SelfdriveD.update_gap_adjust_hold(sd, SimpleNamespace(buttonEvents=press if frame == 0 else []))
    release = [car.CarState.ButtonEvent(type=ButtonType.gapAdjustCruise, pressed=False)]
    was_long_press = SelfdriveD.update_gap_adjust_hold(sd, SimpleNamespace(buttonEvents=release))
    return sd.params.put_bool, was_long_press

  def test_reboots_when_disengaged(self):
    put_bool, was_long_press = self._hold(2.5)
    put_bool.assert_called_once_with("DoSoftReboot", True)
    assert was_long_press

  @parameterized.expand([(True, False), (False, True), (True, True)])
  def test_no_reboot_while_engaged(self, enabled, mads_active):
    put_bool, was_long_press = self._hold(2.5, enabled, mads_active)
    put_bool.assert_not_called()
    assert was_long_press

  def test_short_press(self):
    put_bool, was_long_press = self._hold(0.5)
    put_bool.assert_not_called()
    assert not was_long_press
