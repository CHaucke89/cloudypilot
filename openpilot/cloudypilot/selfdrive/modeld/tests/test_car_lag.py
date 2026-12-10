from opendbc.car.structs import car
from openpilot.common.parameterized import parameterized
from openpilot.common.test import OpenpilotTestCase
from openpilot.cloudypilot.selfdrive.modeld.car_lag import get_car_lat_lag

ANGLE = car.CarParams.SteerControlType.angle
TORQUE = car.CarParams.SteerControlType.torque


class TestCarLag(OpenpilotTestCase):
  @parameterized.expand([
    ("hyundai", ANGLE, 0.0, 0.2),
    ("hyundai", ANGLE, 5.0, 0.2),
    ("hyundai", ANGLE, 7.5, 0.15),
    ("hyundai", ANGLE, 10.0, 0.1),
    ("hyundai", ANGLE, 20.0, 0.0),
    ("hyundai", ANGLE, 30.0, 0.0),
    ("hyundai", TORQUE, 5.0, 0.0),
    ("toyota", ANGLE, 5.0, 0.0),
  ])
  def test_get_car_lat_lag(self, brand, steer_control_type, v_ego, expected):
    CP = car.CarParams.new_message(brand=brand, steerControlType=steer_control_type)
    self.assertAlmostEqual(get_car_lat_lag(CP, v_ego), expected, places=5)
