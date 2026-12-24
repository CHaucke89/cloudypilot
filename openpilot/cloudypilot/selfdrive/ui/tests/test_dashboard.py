import datetime

from openpilot.common.parameterized import parameterized
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.widgets.clock import TIME_ZONES, format_date, format_time, local_now
from openpilot.selfdrive.ui.cloudypilot.widgets.status import device_status

READY = {"alert_count": 0, "connected": True, "hot": False, "always_offroad": False, "enabled": True}


class TestDashboard(OpenpilotTestCase):
  @parameterized.expand([
    ({}, "Ready to drive"),
    ({"enabled": False}, "cloudypilot is off"),
    ({"enabled": False, "always_offroad": True}, "Always Offroad"),
    ({"always_offroad": True, "hot": True}, "Too hot"),
    ({"hot": True, "connected": False}, "No panda"),
    ({"connected": False, "alert_count": 1}, "1 alert"),
    ({"alert_count": 3}, "3 alerts"),
  ])
  def test_status_shows_the_most_important_problem(self, change, text):
    assert device_status(**(READY | change))[0] == text

  @parameterized.expand([(0, "12:05", "00:05"), (9, "9:05", "09:05"), (12, "12:05", "12:05"), (17, "5:05", "17:05")])
  def test_time_format(self, hour, twelve, twenty_four):
    now = datetime.datetime(2026, 12, 24, hour, 5)
    assert format_time(now, use_24h=False) == twelve
    assert format_time(now, use_24h=True) == twenty_four

  def test_date_format(self):
    assert format_date(datetime.datetime(2026, 1, 3)) == "Saturday, January 3"

  def test_time_zones_load(self):
    for zone in TIME_ZONES:
      assert str(local_now(zone).tzinfo) == zone
    assert local_now("not/a zone").tzinfo is datetime.UTC
