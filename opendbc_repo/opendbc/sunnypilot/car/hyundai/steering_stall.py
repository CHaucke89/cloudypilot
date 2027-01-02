STALL_MIN_ANGLE_ERROR = 10.0  # deg
STALL_MAX_RATE = 20.0  # deg/s, the wheel still creeps a few deg/s at the EV9's ~140 deg stop
STALL_FRAMES = 20  # 0.2 s


class SteeringStall:
  """Detects the wheel stopping well short of the requested angle."""

  def __init__(self):
    self.frames = 0

  def update(self, target_angle: float, measured_angle: float, steering_rate: float, active: bool) -> bool:
    error = target_angle - measured_angle
    short_of_target = error * target_angle > 0 and abs(error) > STALL_MIN_ANGLE_ERROR
    if not active or not short_of_target:
      self.frames = 0
    # once stalled, movement is the driver finishing the turn, so only closing the gap ends it
    elif self.frames < STALL_FRAMES:
      self.frames = self.frames + 1 if abs(steering_rate) < STALL_MAX_RATE else 0
    return self.frames >= STALL_FRAMES
