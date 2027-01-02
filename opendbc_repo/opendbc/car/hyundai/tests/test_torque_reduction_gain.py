import unittest

from opendbc.car.hyundai.carcontroller import compute_torque_reduction_gain
from opendbc.testing import parameterized


def settle(steering_torque, target_angle, angle_error, v_ego=15., lat_active=True, gain=1.0, stalled=False):
  for _ in range(200):
    gain = compute_torque_reduction_gain(steering_torque, target_angle, angle_error, v_ego, lat_active, gain, stalled)
  return gain


class TestTorqueReductionGain(unittest.TestCase):
  @parameterized("case, steering_torque, target_angle, angle_error, expected", [
    ("no torque", 0, 10.0, 5.0, 1.0),
    ("light torque toward target", 200, 10.0, 5.0, 1.0),
    ("light torque toward target, right", -200, -10.0, -5.0, 1.0),
    ("light torque against target", 200, -10.0, -5.0, 0.5),
    ("light torque, error within noise", 200, 10.0, 0.3, 0.5),
    ("light torque, target near center", 200, 1.0, 5.0, 0.5),
    ("light torque, target turning the other way", 200, -10.0, 5.0, 0.5),
    ("strong torque toward target", 600, 10.0, 5.0, 0.328),
    ("strong torque against target", 600, -10.0, -5.0, 0.328),
  ])
  def test_settled_gain(self, case, steering_torque, target_angle, angle_error, expected):
    self.assertAlmostEqual(settle(steering_torque, target_angle, angle_error), expected, places=3)

  def test_inactive(self):
    self.assertEqual(settle(200, 10.0, 5.0, lat_active=False), 0.0)

  def test_rate_limited(self):
    gain = compute_torque_reduction_gain(600, -10.0, -5.0, 15., True, 1.0)
    self.assertAlmostEqual(gain, 0.98, places=3)

  def test_stalled_driver_push_releases_fast(self):
    # A driver finishing a turn the EPS stopped short of; the largest step the EV9's MDPS has already taken without a fault
    gain = compute_torque_reduction_gain(600, 176.7, 37., 5., True, 1.0, stalled=True)
    self.assertAlmostEqual(gain, 0.94, places=2)

  def test_stalled_light_push_eases_off(self):
    self.assertEqual(settle(130, 176.7, 37., v_ego=5.), 1.0)
    self.assertLess(settle(130, 176.7, 37., v_ego=5., stalled=True), 0.6)

  def test_stalled_push_away_from_target_is_unchanged(self):
    for torque in (-50, -600):
      self.assertEqual(compute_torque_reduction_gain(torque, 176.7, 37., 5., True, 1.0, stalled=True),
                       compute_torque_reduction_gain(torque, 176.7, 37., 5., True, 1.0))

  def test_stalled_hands_off_keeps_holding(self):
    self.assertEqual(settle(0, 176.7, 37., v_ego=5., stalled=True), 1.0)

  def test_stalled_ramp_up_is_unchanged(self):
    # Light torque toward the target, since hands off never reaches the stalled rate
    self.assertAlmostEqual(compute_torque_reduction_gain(50, 176.7, 37., 5., True, 0.14, stalled=True), 0.16, places=3)
