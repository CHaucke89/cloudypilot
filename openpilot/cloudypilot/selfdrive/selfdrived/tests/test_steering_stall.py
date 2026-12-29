from types import SimpleNamespace

from opendbc.car.hyundai.interface import CarInterface
from opendbc.car.hyundai.values import CAR
from opendbc.car.structs import car
from openpilot.cereal import log
from openpilot.common.realtime import DT_CTRL
from openpilot.common.test import OpenpilotTestCase
from openpilot.cloudypilot.selfdrive.selfdrived.steering_stall import SteeringStallMonitor

SteerControlType = car.CarParams.SteerControlType


class TestSteeringStallMonitor(OpenpilotTestCase):
  def _monitor(self, steer_control_type):
    CP = CarInterface.get_non_essential_params(CAR.KIA_EV9)
    CP.steerControlType = steer_control_type
    return SteeringStallMonitor(CP)

  def _run(self, desired_angle, angle, rate=0., active=True, seconds=0.3):
    monitor = self._monitor(SteerControlType.angle)
    CS = car.CarState(steeringAngleDeg=angle, steeringRateDeg=rate)
    controls_state = log.ControlsState.new_message()
    lac = controls_state.lateralControlState.init("angleState")
    lac.active = active
    lac.steeringAngleDesiredDeg = desired_angle
    for _ in range(int(seconds / DT_CTRL)):
      stalled = monitor.update(CS, lac)
    return stalled

  def test_wheel_held_at_the_steering_limit(self):
    assert self._run(290., 140.)
    assert self._run(-290., -140.)

  def test_wheel_still_turning(self):
    assert not self._run(290., 100., rate=80.)

  def test_not_steering(self):
    assert not self._run(290., 140., active=False)

  def test_torque_steering_car(self):
    # torqueState has no desired angle to compare against
    assert not self._monitor(SteerControlType.torque).update(car.CarState(), SimpleNamespace(active=True))
