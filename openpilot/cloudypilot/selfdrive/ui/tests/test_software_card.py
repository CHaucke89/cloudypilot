import datetime
from unittest import mock

from openpilot.common.parameterized import parameterized
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.widgets import software
from openpilot.selfdrive.ui.cloudypilot.widgets.software import UpdateStatus, read_status

CHECKED = {"UpdaterState": "idle", "LastUpdateTime": datetime.datetime(2026, 12, 24)}


class TestSoftwareCard(OpenpilotTestCase):
  @parameterized.expand([
    ({}, UpdateStatus.UNKNOWN),
    ({"UpdaterState": "idle"}, UpdateStatus.UNKNOWN),
    (CHECKED, UpdateStatus.UP_TO_DATE),
    (CHECKED | {"UpdaterFetchAvailable": True}, UpdateStatus.AVAILABLE),
    (CHECKED | {"UpdaterFetchAvailable": True, "UpdateFailedCount": 1}, UpdateStatus.FAILED),
    (CHECKED | {"UpdateAvailable": True, "UpdateFailedCount": 1}, UpdateStatus.READY),
    (CHECKED | {"UpdateAvailable": True, "UpdaterState": "checking..."}, UpdateStatus.CHECKING),
    (CHECKED | {"UpdaterState": "downloading..."}, UpdateStatus.DOWNLOADING),
    (CHECKED | {"UpdaterState": "finalizing update..."}, UpdateStatus.FINALIZING),
    (CHECKED | {"DisableUpdates": True, "UpdaterFetchAvailable": True}, UpdateStatus.OFF),
  ])
  def test_status_follows_the_updater(self, values, status):
    params = Params()
    for key, value in values.items():
      params.put(key, value, block=True)
    assert read_status(params) == status

  @parameterized.expand([
    (0, "DoSoftReboot", "DoReboot"),
    (1, "DoReboot", "DoSoftReboot"),
  ])
  def test_install_restarts_the_way_that_was_picked(self, button, picked, other):
    with mock.patch.object(software, "sheet_button", side_effect=lambda text, on_click: on_click), \
         mock.patch.object(software, "ActionSheet") as sheet, mock.patch.object(software, "gui_app"), \
         mock.patch.object(software.ui_state, "params", Params()):
      software.install_sheet()
      rows = sheet.call_args.args[1]
      rows[0][button]()
    assert Params().get_bool(picked)
    assert not Params().get_bool(other)
