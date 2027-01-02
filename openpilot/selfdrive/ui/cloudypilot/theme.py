"""Recolors the driving UI in Nord, on top of the shared widgets in system/ui/cloudypilot/lib/theme.py."""
import raylib_nb as rl
from openpilot.cereal import log
from openpilot.selfdrive.ui.layouts.settings import settings
from openpilot.selfdrive.ui.onroad import alert_renderer, augmented_road_view, hud_renderer
from openpilot.selfdrive.ui.sunnypilot.layouts import sidebar as sidebar_sp
from openpilot.selfdrive.ui.sunnypilot.layouts.settings import models as models_sp, sunnylink, trips
from openpilot.selfdrive.ui.ui_state import UIStatus, ui_state
from openpilot.selfdrive.ui.widgets import offroad_alerts, prime, setup
from openpilot.system.ui.cloudypilot.lib import nord, theme as base_theme
from openpilot.system.ui.lib.application import gui_app

AlertStatus = log.SelfdriveState.AlertStatus

# `from x import COLOR` copies the reference, so importers of a constant are listed next to its owner
CONSTANTS = (
  (settings, {
    "SIDEBAR_COLOR": nord.BACKGROUND,
    "PANEL_COLOR": nord.BACKGROUND,
    "CLOSE_BTN_COLOR": nord.CONTROL,
    "CLOSE_BTN_PRESSED": nord.CONTROL_PRESSED,
    "TEXT_NORMAL": nord.TEXT_MUTED,
    "TEXT_SELECTED": nord.TEXT,
  }),
  (models_sp, {"ON_COLOR": nord.NORD14}),
  (sunnylink, {"GREEN": nord.NORD14, "ORANGE": nord.NORD13}),
  (trips, {"CARD_COLOR": nord.SURFACE, "TITLE_COLOR": nord.TEXT_MUTED, "UNIT_COLOR": nord.TEXT_MUTED}),
  (setup, {"CARD_COLOR": nord.SURFACE}),
  (prime.PrimeWidget, {"PRIME_BG_COLOR": nord.SURFACE}),
  (offroad_alerts.AlertColors, {
    "HIGH_SEVERITY": nord.NORD11,
    "LOW_SEVERITY": nord.NORD13,
    "CARD": nord.CONTROL,
    "BACKGROUND": nord.SURFACE,
    "BUTTON": nord.NORD4,
    "BUTTON_PRESSED": nord.TEXT_MUTED,
    "SNOOZE_BG": nord.CONTROL,
    "SNOOZE_BG_PRESSED": nord.CONTROL_PRESSED,
    "TEXT": nord.TEXT,
  }),
  (sidebar_sp.Colors, {
    "GOOD": nord.NORD4,
    "WARNING": nord.NORD13,
    "DANGER": nord.NORD11,
    "PROGRESS": nord.theme.progress,
    "DISABLED": nord.NORD3,
  }),
  (hud_renderer.Colors, {
    "BLACK_TRANSLUCENT": nord.alpha(nord.NORD0, 200),
    "BORDER_TRANSLUCENT": rl.BLANK,
  }),
)

# Prompt and critical alerts keep their full saturation so they stay readable at a glance
TABLES: tuple[tuple[dict, dict], ...] = (
  (augmented_road_view.BORDER_COLORS, {
    UIStatus.DISENGAGED: nord.NORD1,
    UIStatus.OVERRIDE: nord.NORD9,
    UIStatus.ENGAGED: nord.DEEP_RED,
    UIStatus.LAT_ONLY: nord.NORD12,
    UIStatus.LONG_ONLY: nord.NORD13,
  }),
  (alert_renderer.ALERT_COLORS, {AlertStatus.normal: nord.alpha(nord.NORD0, 0xF1)}),
)


def missing_constants() -> list[str]:
  return base_theme.missing_constants() + base_theme.missing_constants(CONSTANTS)


def _follow_setting() -> None:
  nord.set_theme(ui_state.color_theme)


def apply_theme() -> None:
  base_theme.apply_theme()
  base_theme.apply_colors(CONSTANTS, TABLES)
  # Between frames, since params are read on another thread
  gui_app.add_nav_stack_tick(_follow_setting)
