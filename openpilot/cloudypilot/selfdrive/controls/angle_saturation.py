import math

from openpilot.selfdrive.controls.lib.latcontrol_curvature import LAT_ACCEL_SATURATION_THRESHOLD


def angle_limited_by_safety(VM, desired_angle_deg: float, output_angle_deg: float, v_ego: float) -> bool:
  # A fixed degree gap is strict at low speed, where the car's angle filter lags turns, and loose on the highway
  gap_curvature = VM.calc_curvature(math.radians(desired_angle_deg - output_angle_deg), v_ego, 0.)
  return abs(gap_curvature) * v_ego ** 2 > LAT_ACCEL_SATURATION_THRESHOLD
