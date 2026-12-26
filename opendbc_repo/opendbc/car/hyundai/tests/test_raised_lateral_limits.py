import math
import unittest

from opendbc.car import DT_CTRL, gen_empty_fingerprint, structs
from opendbc.car.hyundai.interface import CarInterface
from opendbc.car.hyundai.values import CAR
from opendbc.car.lateral import MAX_LATERAL_ACCEL, MAX_LATERAL_JERK, MAX_RAISED_LATERAL_ACCEL, MAX_RAISED_LATERAL_JERK
from opendbc.safety.tests.common import CANPackerSafety
from opendbc.safety.tests.libsafety import libsafety_py
from opendbc.sunnypilot.car.hyundai.values import HyundaiFlagsSP, HyundaiSafetyFlagsSP
from opendbc.sunnypilot.car.interfaces import setup_interfaces

LKAS_ALT = 0x110


def get_interface(car_name, params_list):
  fingerprint = gen_empty_fingerprint()
  fingerprint[1][0x1cf] = 8
  fingerprint[2][LKAS_ALT] = 32
  CP = CarInterface.get_params(car_name, fingerprint, [], False, False, False)
  CP_SP = CarInterface.get_params_sp(CP, car_name, fingerprint, [], False, False, False)
  setup_interfaces(CarInterface, CP, CP_SP, params_list)
  return CarInterface(CP, CP_SP)


class TestRaisedLateralLimits(unittest.TestCase):
  def tearDown(self):
    libsafety_py.libsafety.set_current_safety_param_sp(0)

  def _hold_max_angle(self, CI, speed, sign, frames=400):
    """Peak lateral accel and jerk while asking for far too much angle, and the number of messages the panda blocked."""
    safety = libsafety_py.libsafety
    safety.set_current_safety_param_sp(CI.CP_SP.safetyParam)
    safety.set_safety_hooks(structs.CarParams.SafetyModel.hyundaiCanfd, CI.CP.safetyConfigs[-1].safetyParam)
    safety.init_tests()
    safety.set_controls_allowed(True)

    packer = CANPackerSafety("hyundai_canfd_generated")
    for _ in range(6):
      safety.safety_rx_hook(packer.make_can_msg_safety("WHEEL_SPEEDS", 1, {f"WHL_Spd{p}Val": speed * 3.6 for p in ("FL", "FR", "RL", "RR")}))

    sent = blocked = 0
    angle = max_step = 0.
    for frame in range(frames):
      CC = structs.CarControl()
      CC.enabled = True
      CC.latActive = frame > 0
      CC.actuators.steeringAngleDeg = sign * 170.
      CI.update([])
      CI.CS.out.vEgo = CI.CS.out.vEgoRaw = speed
      CI.CS.out.steeringAngleDeg = angle
      actuators, can_sends = CI.apply(CC.as_reader(), structs.CarControlSP(), int(frame * DT_CTRL * 1e9))
      max_step = max(max_step, abs(actuators.steeringAngleDeg - angle))
      angle = actuators.steeringAngleDeg
      safety.set_timer(frame * 10000)
      for addr, dat, bus in can_sends:
        if addr == LKAS_ALT:
          sent += 1
          blocked += not safety.safety_tx_hook(libsafety_py.make_CANPacket(addr, bus, dat))
    self.assertEqual(sent, frames)
    lateral_accel, step_accel = (abs(CI.CC.VM.calc_curvature(math.radians(a), speed, 0.)) * speed ** 2 for a in (angle, max_step))
    return lateral_accel, step_accel / DT_CTRL, blocked

  def test_limits_reach_the_wheel(self):
    for params_list, max_accel, max_jerk in (([], MAX_LATERAL_ACCEL, MAX_LATERAL_JERK),
                                             ([{"RaisedLateralLimits": False}], MAX_LATERAL_ACCEL, MAX_LATERAL_JERK),
                                             ([{"RaisedLateralLimits": True}], MAX_RAISED_LATERAL_ACCEL, MAX_RAISED_LATERAL_JERK)):
      for speed in (12., 20., 30.):
        for sign in (-1, 1):
          with self.subTest(params_list=params_list, speed=speed, sign=sign):
            lateral_accel, lateral_jerk, blocked = self._hold_max_angle(get_interface(CAR.KIA_EV9, params_list), speed, sign)
            self.assertAlmostEqual(lateral_accel, max_accel, places=3)
            self.assertAlmostEqual(lateral_jerk, max_jerk, places=3)
            self.assertEqual(blocked, 0)

  def test_panda_blocks_raised_angle_without_flag(self):
    CI = get_interface(CAR.KIA_EV9, [{"RaisedLateralLimits": True}])
    CI.CP_SP.safetyParam &= ~HyundaiSafetyFlagsSP.RAISED_LATERAL_LIMITS
    _, _, blocked = self._hold_max_angle(CI, 20., 1)
    self.assertGreater(blocked, 0)

  def test_torque_steering_car_not_raised(self):
    CI = get_interface(CAR.KIA_EV6, [{"RaisedLateralLimits": True}])
    self.assertFalse(CI.CP_SP.flags & HyundaiFlagsSP.RAISED_LATERAL_LIMITS)
    self.assertFalse(CI.CP_SP.safetyParam & HyundaiSafetyFlagsSP.RAISED_LATERAL_LIMITS)


if __name__ == "__main__":
  unittest.main()
