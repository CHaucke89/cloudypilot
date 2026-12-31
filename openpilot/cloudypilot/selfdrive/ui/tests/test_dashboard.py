import datetime
from unittest.mock import patch

from openpilot.common.parameterized import parameterized
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.widgets import clock
from openpilot.selfdrive.ui.cloudypilot.widgets.card import _shadow_rings
from openpilot.selfdrive.ui.cloudypilot.widgets.status import device_status
from openpilot.system.ui.cloudypilot.lib.clock import TIME_ZONES, format_date, format_time, local_now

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

  @parameterized.expand([(False, False, "5:05"), (True, False, "17:05"), (False, True, "17:05"), (True, True, "17:05")])
  def test_home_clock_format(self, clock_24h, is_metric, text):
    now = datetime.datetime(2026, 12, 24, 17, 5)
    with patch.object(clock, "rl") as rl, patch.object(clock, "gui_app"), patch.object(clock, "gui_label"), \
         patch.object(clock, "system_time_valid", return_value=True), patch.object(clock, "local_now", return_value=now), \
         patch.object(clock.ui_state, "clock_24h", clock_24h), patch.object(clock.ui_state, "is_metric", is_metric):
      clock.ClockWidget()._render(rl.Rectangle(0, 0, 100, 100))
    assert rl.draw_text_ex.call_args.args[1] == text

  def test_date_format(self):
    assert format_date(datetime.datetime(2026, 1, 3)) == "Saturday, January 3"

  def test_time_zones_load(self):
    for zone in TIME_ZONES:
      assert str(local_now(zone).tzinfo) == zone
    assert local_now("not/a zone").tzinfo is datetime.UTC

  def test_shadow_fades_out_from_the_edge(self):
    rings = _shadow_rings(offset=1, blur=2, alpha=0.2)
    assert [start for start, _ in rings] == [-1, 0, 1]
    assert [color.a for _, color in rings] == [35, 16, 3]
