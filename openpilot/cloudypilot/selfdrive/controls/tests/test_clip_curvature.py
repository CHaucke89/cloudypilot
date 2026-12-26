from opendbc.car.lateral import ISO_LATERAL_ACCEL, RAISED_LATERAL_ACCEL
from openpilot.common.parameterized import parameterized
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.controls.lib.drive_helpers import clip_curvature

SPEEDS = [(5.,), (15.,), (30.,)]


class TestClipCurvature(OpenpilotTestCase):
  def _assert_limit(self, v_ego, max_lateral_accel, *args):
    for sign in (1, -1):
      for lat_accel, expected, expected_limited in ((max_lateral_accel - 0.05, max_lateral_accel - 0.05, False),
                                                    (max_lateral_accel + 0.5, max_lateral_accel, True)):
        curvature = sign * lat_accel / v_ego ** 2
        clipped, limited = clip_curvature(v_ego, curvature, curvature, 0., *args)
        self.assertAlmostEqual(clipped * v_ego ** 2, sign * expected, places=5)
        self.assertEqual(limited, expected_limited)

  @parameterized.expand(SPEEDS)
  def test_iso_limit_by_default(self, v_ego):
    self._assert_limit(v_ego, ISO_LATERAL_ACCEL)

  @parameterized.expand(SPEEDS)
  def test_raised_limit(self, v_ego):
    self._assert_limit(v_ego, RAISED_LATERAL_ACCEL, RAISED_LATERAL_ACCEL)
