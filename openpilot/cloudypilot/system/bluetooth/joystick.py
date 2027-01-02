"""Publishes a paired Bluetooth controller as testJoystick, for Joystick Debug Mode."""
from openpilot.cereal import messaging
from openpilot.cloudypilot.system.bluetooth.controller_input import ControllerInput
from openpilot.common.realtime import Ratekeeper

DEADZONE = 0.1  # Xbox sticks can rest several percent off center
EXPO = 0.4


def shape(value: float) -> float:
  magnitude = max(abs(value) - DEADZONE, 0.0) / (1 - DEADZONE)
  magnitude = EXPO * magnitude ** 3 + (1 - EXPO) * magnitude
  return magnitude if value > 0 else -magnitude


def joystick_axes(controller: ControllerInput) -> list[float] | None:
  """Accel and steer from -1 to 1, left positive; None without a usable controller."""
  if controller.connected and not controller.has_axis("left_x"):
    # opened before the kernel had created all of the controller's event nodes
    controller.close()
  if not controller.connected:
    return None
  accel = controller.axis("right_trigger") - controller.axis("left_trigger")
  return [shape(accel), shape(-controller.axis("left_x"))]


def main():
  pm = messaging.PubMaster(["testJoystick"])
  rk = Ratekeeper(100, print_delay_threshold=None)
  controller = ControllerInput()
  while True:
    controller.update()
    # silence, not zeros, without a controller: joystickd then releases the steering instead of centering it
    if (axes := joystick_axes(controller)) is not None:
      msg = messaging.new_message("testJoystick", valid=True)
      msg.testJoystick.axes = axes
      pm.send("testJoystick", msg)
    rk.keep_time()
