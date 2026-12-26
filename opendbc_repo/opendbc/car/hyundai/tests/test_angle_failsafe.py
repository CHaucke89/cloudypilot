import unittest

from opendbc.car import DT_CTRL, gen_empty_fingerprint, structs
from opendbc.car.hyundai.interface import CarInterface
from opendbc.car.hyundai.values import CAR
from opendbc.safety.tests.common import CANPackerSafety
from opendbc.safety.tests.libsafety import libsafety_py
from opendbc.sunnypilot.car.hyundai.lfa_alt import LFA_ALT_MSG
from opendbc.sunnypilot.car.hyundai.values import HyundaiFlagsSP

STEER_MSGS = {0x12a, LFA_ALT_MSG}  # LFA, LFA_ALT


def get_interface(car_name, cam_msgs):
  fingerprint = gen_empty_fingerprint()
  fingerprint[0][0x1cf] = 8
  fingerprint[2].update(dict.fromkeys(cam_msgs, 8))
  CP = CarInterface.get_params(car_name, fingerprint, [], False, False, False)
  CP_SP = CarInterface.get_params_sp(CP, car_name, fingerprint, [], False, False, False)
  return CarInterface(CP, CP_SP)


class TestAngleFailsafe(unittest.TestCase):
  def tearDown(self):
    libsafety_py.libsafety.set_current_safety_param_sp(0)

  def _run(self, CI, speed, wheel_angle, frames=50):
    safety = libsafety_py.libsafety
    safety.set_current_safety_param_sp(CI.CP_SP.safetyParam)
    safety.set_safety_hooks(structs.CarParams.SafetyModel.hyundaiCanfd, CI.CP.safetyConfigs[-1].safetyParam)
    safety.init_tests()
    safety.set_controls_allowed(True)

    packer = CANPackerSafety("hyundai_canfd_generated")
    for _ in range(6):
      safety.safety_rx_hook(packer.make_can_msg_safety("WHEEL_SPEEDS", 0, {f"WHL_Spd{p}Val": speed * 3.6 for p in ("FL", "FR", "RL", "RR")}))
      safety.safety_rx_hook(packer.make_can_msg_safety("MDPS", 0, {"MDPS_EstStrAnglVal": wheel_angle}))

    blocked = 0
    now_nanos = 0
    for frame in range(frames):
      CC = structs.CarControl()
      CC.enabled = True
      CC.latActive = frame > 0
      CI.update([])
      CI.CS.out.vEgo = CI.CS.out.vEgoRaw = speed
      CI.CS.out.steeringAngleDeg = wheel_angle
      _, can_sends = CI.apply(CC.as_reader(), structs.CarControlSP(), now_nanos)
      now_nanos += int(DT_CTRL * 1e9)
      safety.set_timer(frame * 10000)
      for addr, dat, bus in can_sends:
        if addr in STEER_MSGS and not safety.safety_tx_hook(libsafety_py.make_CANPacket(addr, bus, dat)):
          blocked += 1
    return blocked

  def test_engage_past_accel_limit(self):
    for car_name, cam_msgs in ((CAR.KIA_EV9, ()), (CAR.KIA_SPORTAGE_2026, (LFA_ALT_MSG, 0x161, 0x162))):
      CI = get_interface(car_name, cam_msgs)
      assert CI.CP_SP.flags & HyundaiFlagsSP.CANFD_ANGLE_STEERING, car_name
      # 150 deg at 15 m/s is past the lateral accel limit by far more than one jerk step, and under the LFA_ALT 175 deg cap
      self.assertEqual(self._run(CI, 15., 150.), 0, car_name)
      self.assertEqual(self._run(CI, 15., 0.), 0, car_name)
      # the panda clamps the measured angle to the max angle before comparing
      for wheel_angle in (265., -265.):
        self.assertEqual(self._run(CI, 15., wheel_angle), 0, (car_name, wheel_angle))


if __name__ == "__main__":
  unittest.main()
