import numpy as np

from opendbc.car.hyundai.values import CarControllerParams as HyundaiCarControllerParams
from opendbc.car.structs import car


def get_car_lat_lag(CP: car.CarParams, v_ego: float) -> float:
  """Steering lag added on the car side that lagd can't learn, in seconds."""
  if CP.brand == "hyundai" and CP.steerControlType == car.CarParams.SteerControlType.angle:
    return float(np.interp(v_ego, HyundaiCarControllerParams.ANGLE_FILTER_RC_BP, HyundaiCarControllerParams.ANGLE_FILTER_RC_V))
  return 0.0
