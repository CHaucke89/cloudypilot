from unittest import mock

from openpilot.cloudypilot.selfdrive.car import interfaces
from openpilot.cloudypilot.system.manager.hash import get_device_hash, is_owner_device
from openpilot.common.test import OpenpilotTestCase


class TestRaisedLateralLimitsDevice(OpenpilotTestCase):
  def _raised(self, device_hash):
    with mock.patch.object(interfaces, "get_device_hash", return_value=device_hash):
      return interfaces.initialize_params()[0]["RaisedLateralLimits"]

  def test_only_owner_device(self):
    self.assertTrue(self._raised("a9b9c9d65a5b8f02a9e"))
    self.assertFalse(self._raised("a9b9c9d65a5b8f02b9e"))
    self.assertFalse(self._raised("65a5b8f02a9b9c9d9e"))

  def test_other_serials(self):
    # about a quarter of hashes have fewer than three 9s
    for i in range(1000):
      self.assertFalse(is_owner_device(get_device_hash(f"{i:08x}")))
