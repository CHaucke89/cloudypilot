from opendbc.car.structs import car
from opendbc.sunnypilot.car.hyundai.steering_stall import SteeringStall


class SteeringStallMonitor:
  """Tells when the wheel is stuck at the car's steering limit, e.g. an EV9's ~140 deg."""

  def __init__(self, CP):
    # other brands don't all report steeringRateDeg
    self.enabled = CP.brand == "hyundai" and CP.steerControlType == car.CarParams.SteerControlType.angle
    self.stall = SteeringStall()

  def update(self, CS, lac) -> bool:
    return self.enabled and self.stall.update(lac.steeringAngleDesiredDeg, CS.steeringAngleDeg, CS.steeringRateDeg, lac.active)
