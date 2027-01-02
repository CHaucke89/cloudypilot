import unittest

from opendbc.sunnypilot.car.hyundai.steering_stall import STALL_FRAMES, SteeringStall


class TestSteeringStall(unittest.TestCase):
  def setUp(self):
    self.stall = SteeringStall()

  def _run(self, target, angle, rate, active=True, frames=STALL_FRAMES):
    for _ in range(frames):
      stalled = self.stall.update(target, angle, rate, active)
    return stalled

  def test_wheel_stopped_short_of_target(self):
    self.assertFalse(self._run(176.7, 139., 4., frames=STALL_FRAMES - 1))
    self.assertTrue(self._run(176.7, 139., 4., frames=1))

  def test_right_turn(self):
    self.assertTrue(self._run(-176.7, -139., 4.))

  def test_unsigned_and_signed_rate(self):
    self.assertFalse(self._run(-176.7, -110., -80.))
    self.assertFalse(self._run(-176.7, -110., 80.))

  def test_moving_wheel_restarts_the_count(self):
    self._run(176.7, 139., 4., frames=STALL_FRAMES - 1)
    self._run(176.7, 139., 80., frames=1)
    self.assertFalse(self._run(176.7, 139., 4., frames=STALL_FRAMES - 1))

  def test_wheel_near_target(self):
    self.assertFalse(self._run(176.7, 175., 0.))

  def test_wheel_past_target(self):
    self.assertFalse(self._run(100., 139., 0.))

  def test_stays_stalled_while_the_driver_moves_the_wheel(self):
    self._run(176.7, 139., 4.)
    self.assertTrue(self._run(176.7, 150., 200., frames=1))
    self.assertFalse(self._run(176.7, 170., 200., frames=1))

  def test_inactive(self):
    self.assertFalse(self._run(176.7, 139., 0., active=False))
    self._run(176.7, 139., 0.)
    self.assertFalse(self._run(176.7, 139., 0., active=False, frames=1))


if __name__ == "__main__":
  unittest.main()
