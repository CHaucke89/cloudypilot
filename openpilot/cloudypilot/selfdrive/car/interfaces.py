from typing import Any

from openpilot.cloudypilot.system.manager.hash import SerialHash
from openpilot.common.hardware import HARDWARE


def initialize_params() -> list[dict[str, Any]]:
  sh = SerialHash()
  return [{"RaisedLateralLimits": sh.is_owner_device(sh.get_device_hash(HARDWARE.get_serial()))}]
