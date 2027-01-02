import raylib_nb as rl
from openpilot.cereal import log
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.multilang import tr, trn


def device_status(alert_count: int, connected: bool, hot: bool, always_offroad: bool, enabled: bool) -> tuple[str, rl.Color]:
  """The most important thing standing between the car and a drive."""
  if alert_count > 0:
    return trn("{} alert", "{} alerts", alert_count).format(alert_count), nord.NORD11
  if not connected:
    return tr("No panda"), nord.NORD11
  if hot:
    return tr("Too hot"), nord.NORD11
  if always_offroad:
    return tr("Always Offroad"), nord.NORD13
  if not enabled:
    return tr("cloudypilot is off"), nord.NORD13
  return tr("Ready to drive"), nord.NORD14


def current_status(alert_count: int) -> tuple[str, rl.Color]:
  return device_status(
    alert_count,
    connected=ui_state.panda_type != log.PandaState.PandaType.unknown,
    hot=ui_state.sm["deviceState"].thermalStatus != log.DeviceState.ThermalStatus.ok,
    always_offroad=ui_state.params.get_bool("OffroadMode"),
    enabled=ui_state.params.get_bool("OpenpilotEnabledToggle"),
  )
