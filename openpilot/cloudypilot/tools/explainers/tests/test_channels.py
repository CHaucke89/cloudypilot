import unittest

from openpilot.cloudypilot.tools.explainers.channels import ALLOWED_FIELDS, hold, read_channels, time_grid
from openpilot.cloudypilot.tools.explainers.tests.fake_log import init_data, message


class TestReadChannels(unittest.TestCase):
  def test_only_allowlisted_services_and_fields(self):
    ch = read_channels([
      message("gpsLocation", 1., latitude=37.1, longitude=-122.1),
      message("carState", 1., vEgo=5., leftBlinker=False, rightBlinker=True, steeringAngleDeg=2., steeringPressed=False, yawRate=0.3),
      message("carControl", 1., enabled=True, latActive=True, orientationNED=[1., 2., 3.]),
    ])
    self.assertEqual(set(ch.samples), set(ALLOWED_FIELDS))
    for service, fields in ALLOWED_FIELDS.items():
      self.assertEqual(set(ch.samples[service][0][1]), set(fields))

  def test_only_allowlisted_params(self):
    ch = read_channels([init_data({"IsMetric": b"1", "BlinkerMinLateralControlSpeed": b"25", "DongleId": b"abc", "GithubUsername": b"me"})])
    self.assertEqual(ch.params, {"IsMetric": "1", "BlinkerMinLateralControlSpeed": "25"})
    self.assertEqual(ch.commit, "0123456")

  def test_samples_sorted_and_relative_time(self):
    ch = read_channels([
      message("carControl", 12., enabled=True, latActive=True),
      message("carControl", 10., enabled=False, latActive=False),
      message("carState", 11., vEgo=1., leftBlinker=False, rightBlinker=False, steeringAngleDeg=0., steeringPressed=False),
    ])
    self.assertEqual([t for t, _ in ch.samples["carControl"]], [10., 12.])
    self.assertAlmostEqual(ch.t0, 10.)
    self.assertAlmostEqual(ch.duration, 2.)


class TestResample(unittest.TestCase):
  def test_time_grid_includes_both_ends(self):
    self.assertEqual(time_grid(0., 1., 4.), [0., 0.25, 0.5, 0.75, 1.])

  def test_hold_takes_latest_sample_at_or_before(self):
    samples = [(0., {"x": 1}), (1., {"x": 2}), (2., {"x": 3})]
    self.assertEqual(hold(samples, [-1., 0., 0.5, 1., 1.99, 5.], "x"), [1, 1, 1, 2, 2, 3])

  def test_hold_without_samples(self):
    with self.assertRaises(ValueError):
      hold([], [0.], "x")


if __name__ == "__main__":
  unittest.main()
