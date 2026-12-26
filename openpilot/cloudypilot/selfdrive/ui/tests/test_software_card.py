import datetime

from openpilot.common.parameterized import parameterized
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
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
