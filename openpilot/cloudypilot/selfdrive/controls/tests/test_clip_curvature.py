from opendbc.car.lateral import ISO_LATERAL_ACCEL
from openpilot.common.parameterized import parameterized
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.controls.lib.drive_helpers import clip_curvature

SPEEDS = [(5.,), (15.,), (30.,)]


class TestClipCurvature(OpenpilotTestCase):
  def _clip_steady(self, v_ego, lat_accel, roll=0.):
    curvature = lat_accel / v_ego ** 2
    return clip_curvature(v_ego, curvature, curvature, roll)

  @parameterized.expand(SPEEDS)
  def test_allows_opendbc_lateral_accel(self, v_ego):
    clipped, limited = self._clip_steady(v_ego, ISO_LATERAL_ACCEL - 0.05)
    self.assertAlmostEqual(clipped * v_ego ** 2, ISO_LATERAL_ACCEL - 0.05, places=5)
    self.assertFalse(limited)

  @parameterized.expand(SPEEDS)
  def test_clips_above_opendbc_lateral_accel(self, v_ego):
    for sign in (1, -1):
      clipped, limited = self._clip_steady(v_ego, sign * (ISO_LATERAL_ACCEL + 0.5))
      self.assertAlmostEqual(clipped * v_ego ** 2, sign * ISO_LATERAL_ACCEL, places=5)
      self.assertTrue(limited)
