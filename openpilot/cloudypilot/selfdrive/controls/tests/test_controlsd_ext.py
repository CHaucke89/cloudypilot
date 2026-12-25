import math
from unittest import mock

from opendbc.car.hyundai.interface import CarInterface
from opendbc.car.hyundai.values import CAR
from opendbc.car.lateral import ISO_LATERAL_ACCEL, RAISED_LATERAL_ACCEL
from opendbc.car.vehicle_model import VehicleModel
from opendbc.sunnypilot.car.hyundai.values import HyundaiFlagsSP
from openpilot.cereal import log
from openpilot.common.parameterized import parameterized
from openpilot.common.test import OpenpilotTestCase
from openpilot.cloudypilot.selfdrive.controls.controlsd_ext import ControlsExtCP
from openpilot.selfdrive.controls.lib.latcontrol_curvature import LAT_ACCEL_SATURATION_THRESHOLD


class TestControlsExtCP(OpenpilotTestCase):
  def _get_steer_ratio(self, use_custom_sr: bool, learned_sr: float, custom_sr: float) -> float:
    params = mock.MagicMock()
    params.get_bool.side_effect = lambda key: {"UseCustomSR": use_custom_sr}[key]
    params.get.side_effect = lambda key, return_default=False: {"CustomSR": custom_sr}[key]

    lp = log.VehicleParameters.new_message()
    lp.steerRatio = learned_sr
    return ControlsExtCP(params).get_steer_ratio(lp)

  @parameterized.expand([
    (False, 12.0, 13.0, 12.0),     # learned when custom disabled
    (True, 12.0, 13.0, 13.0),      # custom when custom enabled
    (False, 0.05, 13.0, 0.1),      # learned clamped when custom disabled
    (True, 12.0, 0.05, 0.1),       # custom clamped when custom enabled
    (True, 12.0, 15.456, 15.46),   # custom rounded to 2 decimals
  ])
  def test_get_steer_ratio(self, use_custom_sr, learned_sr, custom_sr, expected):
    self.assertAlmostEqual(self._get_steer_ratio(use_custom_sr, learned_sr, custom_sr), expected, places=5)

  @parameterized.expand([
    ("hyundai", HyundaiFlagsSP.RAISED_LATERAL_LIMITS, RAISED_LATERAL_ACCEL),
    ("hyundai", 0, ISO_LATERAL_ACCEL),
    ("tesla", HyundaiFlagsSP.RAISED_LATERAL_LIMITS, ISO_LATERAL_ACCEL),
  ])
  def test_get_max_lateral_accel(self, brand, flags, expected):
    ext = ControlsExtCP(mock.MagicMock())
    self.assertEqual(ext.get_max_lateral_accel(mock.Mock(brand=brand), mock.Mock(flags=flags)), expected)


class TestAngleSaturation(OpenpilotTestCase):
  @classmethod
  def setUpClass(cls):
    super().setUpClass()
    cls.VM = VehicleModel(CarInterface.get_non_essential_params(CAR.KIA_EV9))
    cls.ext = ControlsExtCP(mock.MagicMock())

  def _threshold_deg(self, v_ego):
    return math.degrees(self.VM.get_steer_from_curvature(LAT_ACCEL_SATURATION_THRESHOLD / v_ego ** 2, v_ego, 0.))

  def test_threshold_scales_with_speed(self):
    self.assertGreater(self._threshold_deg(10.), 10.)
    self.assertLess(self._threshold_deg(30.), 3.5)

  def test_gap_around_threshold(self):
    for v_ego in (5., 10., 20., 30.):
      threshold = self._threshold_deg(v_ego)
      for sign in (1, -1):
        self.assertFalse(self.ext.angle_limited_by_safety(self.VM, 10. + sign * threshold * 0.95, 10., v_ego))
        self.assertTrue(self.ext.angle_limited_by_safety(self.VM, 10. + sign * threshold * 1.05, 10., v_ego))

  def test_low_speed_lag_not_limited(self):
    self.assertFalse(self.ext.angle_limited_by_safety(self.VM, 20., 12., 7.))

  def test_standstill_never_limited(self):
    self.assertFalse(self.ext.angle_limited_by_safety(self.VM, 90., 0., 0.))
