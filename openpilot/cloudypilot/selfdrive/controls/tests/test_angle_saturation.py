import math

from opendbc.car.hyundai.interface import CarInterface
from opendbc.car.hyundai.values import CAR
from opendbc.car.vehicle_model import VehicleModel
from openpilot.common.test import OpenpilotTestCase
from openpilot.cloudypilot.selfdrive.controls.angle_saturation import angle_limited_by_safety
from openpilot.selfdrive.controls.lib.latcontrol_curvature import LAT_ACCEL_SATURATION_THRESHOLD


class TestAngleSaturation(OpenpilotTestCase):
  @classmethod
  def setUpClass(cls):
    super().setUpClass()
    cls.VM = VehicleModel(CarInterface.get_non_essential_params(CAR.KIA_EV9))

  def _threshold_deg(self, v_ego):
    return math.degrees(self.VM.get_steer_from_curvature(LAT_ACCEL_SATURATION_THRESHOLD / v_ego ** 2, v_ego, 0.))

  def test_threshold_scales_with_speed(self):
    self.assertGreater(self._threshold_deg(10.), 10.)
    self.assertLess(self._threshold_deg(30.), 3.5)

  def test_gap_around_threshold(self):
    for v_ego in (5., 10., 20., 30.):
      threshold = self._threshold_deg(v_ego)
      for sign in (1, -1):
        self.assertFalse(angle_limited_by_safety(self.VM, 10. + sign * threshold * 0.95, 10., v_ego))
        self.assertTrue(angle_limited_by_safety(self.VM, 10. + sign * threshold * 1.05, 10., v_ego))

  def test_low_speed_lag_not_limited(self):
    self.assertFalse(angle_limited_by_safety(self.VM, 20., 12., 7.))

  def test_standstill_never_limited(self):
    self.assertFalse(angle_limited_by_safety(self.VM, 90., 0., 0.))
