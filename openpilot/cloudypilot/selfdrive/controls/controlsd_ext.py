import math

from opendbc.car.lateral import RAISED_LATERAL_ACCEL
from opendbc.sunnypilot.car.hyundai.values import HyundaiFlagsSP
from openpilot.common.params import Params
from openpilot.selfdrive.controls.lib.drive_helpers import MAX_LATERAL_ACCEL_NO_ROLL
from openpilot.selfdrive.controls.lib.latcontrol_curvature import LAT_ACCEL_SATURATION_THRESHOLD


class ControlsExtCP:
  def __init__(self, params: Params):
    self.params = params

  # Determine if we're using the learned steer ratio or a custom fixed value
  def get_steer_ratio(self, lp):
    if self.params.get_bool("UseCustomSR"):
      custom_sr = self.params.get("CustomSR", return_default=True)
      return max(round(custom_sr, 2), 0.1)
    return max(lp.steerRatio, 0.1)

  # CP_SP.flags bits are reused across brands, so the brand has to be checked too
  def get_max_lateral_accel(self, CP, CP_SP) -> float:
    raised = CP.brand == "hyundai" and CP_SP.flags & HyundaiFlagsSP.RAISED_LATERAL_LIMITS
    return RAISED_LATERAL_ACCEL if raised else MAX_LATERAL_ACCEL_NO_ROLL

  def angle_limited_by_safety(self, VM, desired_angle_deg: float, output_angle_deg: float, v_ego: float) -> bool:
    # A fixed degree gap is strict at low speed, where the car's angle filter lags turns, and loose on the highway
    gap_curvature = VM.calc_curvature(math.radians(desired_angle_deg - output_angle_deg), v_ego, 0.)
    return abs(gap_curvature) * v_ego ** 2 > LAT_ACCEL_SATURATION_THRESHOLD
