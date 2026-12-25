from typing import Any

from openpilot.cloudypilot.system.manager.hash import get_device_hash, is_owner_device
from openpilot.common.hardware import HARDWARE


def initialize_params() -> list[dict[str, Any]]:
  return [{"RaisedLateralLimits": is_owner_device(get_device_hash(HARDWARE.get_serial()))}]
