import unittest

from opendbc.car import DT_CTRL, structs
from opendbc.car.hyundai.tests.test_angle_failsafe import get_interface
from opendbc.car.hyundai.values import CAR


class TestSteeringStallHandover(unittest.TestCase):
  def _gains(self, wheel_angle, rate, driver_torque):
    """Gains from the frame the driver starts pushing, after 1 s of asking for a full turn."""
    CI = get_interface(CAR.KIA_EV9, ())
    gains = []
    for frame in range(150):
      pushing = frame >= 100
      CI.update([])
      CI.CS.out = structs.CarState(vEgo=5., vEgoRaw=5., steeringAngleDeg=wheel_angle, steeringRateDeg=rate,
                                   steeringTorque=driver_torque if pushing else 0.)
      CC = structs.CarControl(enabled=True, latActive=True)
      CC.actuators.steeringAngleDeg = 290.
      actuators, _ = CI.apply(CC.as_reader(), structs.CarControlSP(), int(frame * DT_CTRL * 1e9))
      if pushing:
        gains.append(actuators.torqueOutputCan)
    return gains

  def test_released_within_200ms_at_the_140_deg_stop(self):
    gains = self._gains(140., 0., 1500.)
    self.assertGreater(gains[0], 0.9)
    self.assertLess(gains[20], 0.2)

  def test_normal_ramp_while_the_wheel_still_turns(self):
    self.assertGreater(self._gains(140., 80., 1500.)[20], 0.5)


if __name__ == "__main__":
  unittest.main()
