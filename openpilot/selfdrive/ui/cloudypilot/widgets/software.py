import subprocess
import threading
import time
from enum import Enum

from openpilot.common.basedir import BASEDIR
from openpilot.common.git import get_branch, get_short_branch
from openpilot.common.swaglog import cloudlog
from openpilot.selfdrive.ui.cloudypilot.widgets.card import ActionSheet, Card, confirm, sheet_button
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.lib.multilang import tr

UPDATE_REMOTE = "origin"
UPDATE_BRANCH = get_branch().split("/", 1)[-1]
UPDATER_POLL_S = 1.0

HARD_UPDATE_COMMANDS = (
  ["git", "fetch", UPDATE_REMOTE],
  ["git", "reset", "--hard", f"{UPDATE_REMOTE}/{UPDATE_BRANCH}"],
  ["git", "submodule", "update", "--init", "--recursive"],
)

SOFT_UPDATE_COMMANDS = (
  ["git", "pull", UPDATE_REMOTE],
  ["git", "submodule", "update", "--init", "--recursive"],
)


class UpdateCheck(Enum):
  NONE = 0
  FAST_FORWARD = 1
  DIVERGED = 2


class SoftwareWidget(Card):
  def __init__(self):
    super().__init__(lambda: tr("Software"))
    self._open_software_callback = None
    self._updating = False
    self._checking = False
    self._check_result: UpdateCheck | None = None
    self._check_failed = False
    self._updater_text = ""
    self._last_poll = 0.0

    check_button = sheet_button(lambda: tr("Check for Updates"), self._start_check)
    branch_button = sheet_button(lambda: tr("Change Branch"), self._open_software)
    soft_button = sheet_button(lambda: tr("Soft Update"), self._confirm_soft_update)
    hard_button = sheet_button(lambda: tr("Hard Update"), self._confirm_hard_update)
    check_button.set_enabled(lambda: not self._busy)
    branch_button.set_enabled(lambda: not self._updating)
    # unchecked (or failed check) keeps both enabled so a hard reset is always reachable
    soft_button.set_enabled(lambda: not self._busy and self._check_result in (None, UpdateCheck.FAST_FORWARD))
    hard_button.set_enabled(lambda: not self._busy and self._check_result in (None, UpdateCheck.DIVERGED))

    self._sheet = ActionSheet(self._headline, [[check_button, branch_button], [soft_button, hard_button]],
                              subtitle=lambda: ui_state.params.get("UpdaterCurrentDescription") or get_short_branch())
    self.set_click_callback(lambda: gui_app.push_widget(self._sheet))

  @property
  def _busy(self) -> bool:
    return self._updating or self._checking

  def set_open_software_callback(self, callback):
    self._open_software_callback = callback

  def _open_software(self):
    gui_app.pop_widget()
    if self._open_software_callback:
      self._open_software_callback()

  def _confirm_soft_update(self):
    confirm(tr("Are you sure you want to soft update?"), tr("Soft Update"), lambda: self._start_update(SOFT_UPDATE_COMMANDS))

  def _confirm_hard_update(self):
    confirm(tr("Are you sure you want to hard update? This discards local changes."), tr("Hard Update"),
            lambda: self._start_update(HARD_UPDATE_COMMANDS), danger=True)

  def _start_update(self, commands):
    if self._updating:
      return
    self._updating = True
    threading.Thread(target=self._run_update, args=(commands,), daemon=True).start()

  def _start_check(self):
    if self._checking or self._updating:
      return
    self._checking = True
    self._check_failed = False
    threading.Thread(target=self._run_check, daemon=True).start()

  def _run_check(self):
    try:
      subprocess.run(["git", "fetch", UPDATE_REMOTE], cwd=BASEDIR, check=True, capture_output=True, text=True)
      head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BASEDIR, text=True).strip()
      remote = subprocess.check_output(["git", "rev-parse", f"{UPDATE_REMOTE}/{UPDATE_BRANCH}"], cwd=BASEDIR, text=True).strip()
      if head == remote:
        self._check_result = UpdateCheck.NONE
      elif subprocess.run(["git", "merge-base", "--is-ancestor", head, remote], cwd=BASEDIR).returncode == 0:
        self._check_result = UpdateCheck.FAST_FORWARD
      else:
        # also covers remote rewound behind HEAD, which only a hard reset can follow
        self._check_result = UpdateCheck.DIVERGED
    except subprocess.CalledProcessError as e:
      cloudlog.error(f"update check failed: {' '.join(e.cmd)}: {e.stderr}")
      self._check_result = None
      self._check_failed = True
    except Exception:
      cloudlog.exception("update check failed")
      self._check_result = None
      self._check_failed = True
    finally:
      self._checking = False

  def _update_state(self):
    if time.monotonic() - self._last_poll >= UPDATER_POLL_S:
      self._last_poll = time.monotonic()
      self._updater_text = self._updater_status()

  @staticmethod
  def _updater_status() -> str:
    """What the background updater last found, for before a manual check."""
    params = ui_state.params
    if params.get_bool("UpdateAvailable") or params.get_bool("UpdaterFetchAvailable"):
      return tr("Update available")
    if params.get_bool("DisableUpdates") or params.get("UpdaterState") is None or (params.get("UpdateFailedCount") or 0) > 0:
      return tr("Not checked yet")
    return tr("Up to date")

  def _headline(self) -> str:
    if self._updating:
      return tr("Updating...")
    if self._checking:
      return tr("Checking for updates...")
    if self._check_failed:
      return tr("Couldn't check for updates")
    if self._check_result == UpdateCheck.NONE:
      return tr("Up to date")
    if self._check_result == UpdateCheck.FAST_FORWARD:
      return tr("Update available")
    if self._check_result == UpdateCheck.DIVERGED:
      return tr("Branch was force-pushed")
    return self._updater_text

  def _footer(self) -> str:
    return get_short_branch()

  def _run_update(self, commands):
    cmd: list[str] = []
    try:
      for cmd in commands:
        subprocess.run(cmd, cwd=BASEDIR, check=True, capture_output=True, text=True)
      ui_state.params.put_bool("DoSoftReboot", True)
    except subprocess.CalledProcessError as e:
      cloudlog.error(f"immediate update failed: {' '.join(cmd)}: {e.stderr}")
      self._updating = False
    except Exception:
      cloudlog.exception("immediate update failed")
      self._updating = False
