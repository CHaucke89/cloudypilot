import datetime
import zoneinfo

import raylib_nb as rl
from openpilot.common.time_helpers import system_time_valid
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app, FontWeight, FONT_SCALE
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.widgets import Widget
from openpilot.system.ui.widgets.label import gui_label

TIME_FONT_SIZE = 190
TIME_LETTER_SPACING = -6
DATE_FONT_SIZE = 48
DATE_OFFSET_Y = 232

TIME_ZONES = {
  "America/New_York": "Eastern",
  "America/Chicago": "Central",
  "America/Denver": "Mountain",
  "America/Phoenix": "Arizona",
  "America/Los_Angeles": "Pacific",
  "America/Anchorage": "Alaska",
  "Pacific/Honolulu": "Hawaii",
}


def local_now(zone: str) -> datetime.datetime:
  # The device's own clock always runs in UTC
  try:
    return datetime.datetime.now(zoneinfo.ZoneInfo(zone))
  except (zoneinfo.ZoneInfoNotFoundError, ValueError):
    return datetime.datetime.now(datetime.UTC)


def format_time(now: datetime.datetime, use_24h: bool) -> str:
  return f"{now:%H:%M}" if use_24h else f"{now.hour % 12 or 12}:{now:%M}"


def format_date(now: datetime.datetime) -> str:
  return f"{now:%A, %B} {now.day}"


class ClockWidget(Widget):
  def _render(self, rect: rl.Rectangle):
    if system_time_valid():
      now = local_now(ui_state.time_zone)
      time_text, date_text = format_time(now, ui_state.is_metric), format_date(now)
    else:
      time_text, date_text = "--:--", tr("Waiting for the time")

    rl.draw_text_ex(gui_app.font(FontWeight.MEDIUM), time_text, rl.Vector2(rect.x - 6, rect.y), TIME_FONT_SIZE, TIME_LETTER_SPACING, nord.TEXT)
    gui_label(rl.Rectangle(rect.x + 4, rect.y + DATE_OFFSET_Y, rect.width, DATE_FONT_SIZE * FONT_SCALE), date_text, DATE_FONT_SIZE, nord.TEXT_MUTED)
