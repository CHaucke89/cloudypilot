from opendbc.car.structs import car
from opendbc.sunnypilot.car.hyundai.steering_stall import SteeringStall


class SteeringStallMonitor:
  def __init__(self, CP):
    # TODO: narrow the scope to the EV9 only?
    self.enabled = CP.brand == "hyundai" and CP.steerControlType == car.CarParams.SteerControlType.angle
    self.stall = SteeringStall()

  def update(self, CS, lac) -> bool:
    return self.enabled and self.stall.update(lac.steeringAngleDesiredDeg, CS.steeringAngleDeg, CS.steeringRateDeg, lac.active)
