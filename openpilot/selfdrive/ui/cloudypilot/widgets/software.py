import signal
import subprocess
import time
from enum import Enum

from openpilot.common.git import get_short_branch
from openpilot.common.params import Params
from openpilot.selfdrive.ui.cloudypilot.widgets.card import ActionSheet, Card, sheet_button
from openpilot.selfdrive.ui.layouts.settings.software import UPDATED_TIMEOUT
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.lib.multilang import tr, tr_noop

POLL_S = 0.5


class UpdateStatus(Enum):
  OFF = tr_noop("Updates are off")
  UNKNOWN = tr_noop("Not checked yet")
  CHECKING = tr_noop("Checking for updates...")
  DOWNLOADING = tr_noop("Downloading update...")
  FINALIZING = tr_noop("Finalizing update...")
  READY = tr_noop("Update ready to install")
  FAILED = tr_noop("Couldn't check for updates")
  AVAILABLE = tr_noop("Update available")
  UP_TO_DATE = tr_noop("Up to date")


BUSY_STATUS = {
  "checking...": UpdateStatus.CHECKING,
  "downloading...": UpdateStatus.DOWNLOADING,
  "finalizing update...": UpdateStatus.FINALIZING,
}


def read_status(params: Params) -> UpdateStatus:
  if params.get_bool("DisableUpdates"):
    return UpdateStatus.OFF
  state = params.get("UpdaterState")
  if state is None:
    return UpdateStatus.UNKNOWN
  if state != "idle":
    return BUSY_STATUS.get(state, UpdateStatus.CHECKING)
  if params.get_bool("UpdateAvailable"):
    return UpdateStatus.READY
  if (params.get("UpdateFailedCount") or 0) > 0:
    return UpdateStatus.FAILED
  if params.get_bool("UpdaterFetchAvailable"):
    return UpdateStatus.AVAILABLE
  return UpdateStatus.UP_TO_DATE if params.get("LastUpdateTime") else UpdateStatus.UNKNOWN


def signal_updater(sig: signal.Signals):
  subprocess.run(["pkill", f"-{sig.name}", "-f", "openpilot.system.updated.updated"], check=False)


def install_sheet() -> ActionSheet:
  def install(param: str):
    gui_app.pop_widget()
    ui_state.params.put_bool(param, True, block=True)

  return ActionSheet(lambda: tr("Install Update"), [[
    sheet_button(lambda: tr("Soft Reboot"), lambda: install("DoSoftReboot")),
    sheet_button(lambda: tr("Reboot"), lambda: install("DoReboot")),
  ]], subtitle=lambda: tr("Soft Reboot is faster and only restarts cloudypilot.\nInstalling discards local changes."))


class SoftwareWidget(Card):
  """Shows and controls the same background updater as the Software settings tab."""
  def __init__(self):
    super().__init__(lambda: tr("Software"), nord.theme.software_card)
    self._open_software_callback = None
    self._status = UpdateStatus.UNKNOWN
    self._can_download = False
    self._target_branch = get_short_branch()
    self._details = ""
    self._last_poll = 0.0
    self._requested: UpdateStatus | None = None
    self._request_time = 0.0

    fetch_button = sheet_button(lambda: tr("Download Update") if self._can_download else tr("Check for Updates"), self._check_or_download)
    branch_button = sheet_button(lambda: tr("Change Branch"), self._open_software)
    self._install_sheet = install_sheet()
    install_button = sheet_button(lambda: tr("Install Update"), lambda: gui_app.push_widget(self._install_sheet))
    fetch_button.set_enabled(lambda: self._status not in (UpdateStatus.OFF, *BUSY_STATUS.values()))
    install_button.set_enabled(lambda: self._status == UpdateStatus.READY)

    self._sheet = ActionSheet(self._headline, [[fetch_button, branch_button], [install_button]], subtitle=lambda: self._details)
    self.set_click_callback(lambda: gui_app.push_widget(self._sheet))

  def set_open_software_callback(self, callback):
    self._open_software_callback = callback

  def _open_software(self):
    gui_app.pop_widget()
    if self._open_software_callback:
      self._open_software_callback()

  def _check_or_download(self):
    self._requested = UpdateStatus.DOWNLOADING if self._can_download else UpdateStatus.CHECKING
    self._request_time = time.monotonic()
    self._status = self._requested
    signal_updater(signal.SIGHUP if self._can_download else signal.SIGUSR1)

  def _refresh(self):
    now = time.monotonic()
    if now - self._last_poll < POLL_S:
      return
    self._last_poll = now

    params = ui_state.params
    self._status = read_status(params)
    # The updater takes a moment to react, so show what was asked for until it does
    if self._status in BUSY_STATUS.values() or now - self._request_time > UPDATED_TIMEOUT:
      self._requested = None
    self._status = self._requested or self._status

    self._can_download = self._status in (UpdateStatus.AVAILABLE, UpdateStatus.READY) and params.get_bool("UpdaterFetchAvailable")
    self._target_branch = params.get("UpdaterTargetBranch") or get_short_branch()
    details = [
      tr("Current version: {}").format(params.get("UpdaterCurrentDescription") or get_short_branch()),
      tr("Target branch: {}").format(self._target_branch),
    ]
    if self._status == UpdateStatus.READY:
      details.append(tr("New version: {}").format(params.get("UpdaterNewDescription") or ""))
    self._details = "\n".join(details)

  def _headline(self) -> str:
    # Called every frame by the card, or by the sheet while it covers the card
    self._refresh()
    return tr(self._status.value)

  def _footer(self) -> str:
    if self._target_branch == get_short_branch():
      return self._target_branch
    return tr("Target branch: {}").format(self._target_branch)
