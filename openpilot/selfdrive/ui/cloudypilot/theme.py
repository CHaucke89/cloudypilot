"""Recolors stock and sunnypilot widgets in Nord by overriding their module and class constants."""
import raylib_nb as rl
from openpilot.cereal import log
from openpilot.common.swaglog import cloudlog
from openpilot.selfdrive.ui.layouts.settings import settings
from openpilot.selfdrive.ui.onroad import alert_renderer, augmented_road_view, hud_renderer
from openpilot.selfdrive.ui.sunnypilot.layouts import sidebar as sidebar_sp
from openpilot.selfdrive.ui.sunnypilot.layouts.settings import models as models_sp, sunnylink, trips
from openpilot.selfdrive.ui.ui_state import UIStatus
from openpilot.selfdrive.ui.widgets import offroad_alerts, prime, setup
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.sunnypilot.widgets import download_status, list_view as list_view_sp, progress_bar
from openpilot.system.ui.widgets import button, confirm_dialog, label, list_view, network, option_dialog, scroller_tici, toggle
from openpilot.system.ui.widgets.button import ButtonStyle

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
  (list_view, {
    "ITEM_TEXT_COLOR": nord.TEXT,
    "ITEM_TEXT_VALUE_COLOR": nord.TEXT_MUTED,
    "ITEM_DESC_TEXT_COLOR": nord.TEXT_MUTED,
  }),
  (toggle, {
    "ON_COLOR": nord.ACCENT,
    "OFF_COLOR": nord.NORD3,
    "KNOB_COLOR": nord.NORD6,
    "DISABLED_ON_COLOR": nord.ACCENT_DISABLED,
    "DISABLED_OFF_COLOR": nord.CONTROL_DISABLED,
    "DISABLED_KNOB_COLOR": nord.CONTROL_PRESSED,
  }),
  (scroller_tici, {"LINE_COLOR": nord.DIVIDER}),
  (list_view_sp, {"LINE_COLOR": nord.DIVIDER}),
  (network, {
    "NAV_BTN_COLOR": nord.CONTROL,
    "NAV_BTN_PRESSED_COLOR": nord.CONTROL_PRESSED,
    "LINE_COLOR": nord.DIVIDER,
  }),
  (confirm_dialog, {"BACKGROUND_COLOR": nord.SURFACE, "TEXT_COLOR": nord.TEXT}),
  (option_dialog, {"BACKGROUND_COLOR": nord.SURFACE}),
  (models_sp, {"ON_COLOR": nord.NORD14}),
  (sunnylink, {"GREEN": nord.NORD14, "ORANGE": nord.NORD13}),
  (trips, {"CARD_COLOR": nord.SURFACE, "TITLE_COLOR": nord.TEXT_MUTED, "UNIT_COLOR": nord.TEXT_MUTED}),
  (label, {"FADE_COLOR": nord.BACKGROUND}),
  (progress_bar, {"FILL_COLOR": nord.ACCENT}),
  (download_status, {"RAIL_COLOR": nord.CONTROL, "FILL_COLOR": nord.NORD8, "TEXT_COLOR": nord.TEXT}),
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
    "PROGRESS": nord.NORD8,
    "DISABLED": nord.NORD3,
  }),
  (hud_renderer.Colors, {
    "BLACK_TRANSLUCENT": nord.alpha(nord.NORD0, 200),
    "BORDER_TRANSLUCENT": rl.BLANK,
  }),
)

# Colors that signal engagement or an alert's urgency keep their full saturation so they stay readable at a glance
TABLES: tuple[tuple[dict, dict], ...] = (
  (button.BUTTON_TEXT_COLOR, {
    ButtonStyle.NORMAL: nord.TEXT,
    ButtonStyle.PRIMARY: nord.TEXT,
    ButtonStyle.DANGER: nord.TEXT,
    ButtonStyle.TRANSPARENT_WHITE_TEXT: nord.TEXT,
    ButtonStyle.TRANSPARENT_WHITE_BORDER: nord.TEXT,
    ButtonStyle.ACTION: nord.TEXT_INK,
    ButtonStyle.LIST_ACTION: nord.TEXT,
    ButtonStyle.NO_EFFECT: nord.TEXT,
    ButtonStyle.KEYBOARD: nord.TEXT,
    ButtonStyle.FORGET_WIFI: nord.TEXT_INK,
    ButtonStyle.PILL: nord.TEXT,
  }),
  (button.BUTTON_BACKGROUND_COLORS, {
    ButtonStyle.NORMAL: nord.CONTROL,
    ButtonStyle.PRIMARY: nord.ACCENT,
    ButtonStyle.DANGER: nord.NORD11,
    ButtonStyle.TRANSPARENT: rl.BLANK,
    ButtonStyle.ACTION: nord.NORD4,
    ButtonStyle.LIST_ACTION: nord.CONTROL,
    ButtonStyle.NO_EFFECT: nord.CONTROL,
    ButtonStyle.KEYBOARD: nord.CONTROL,
    ButtonStyle.FORGET_WIFI: nord.NORD4,
    ButtonStyle.PILL: nord.CONTROL,
  }),
  (button.BUTTON_PRESSED_BACKGROUND_COLORS, {
    ButtonStyle.NORMAL: nord.CONTROL_PRESSED,
    ButtonStyle.PRIMARY: nord.ACCENT_PRESSED,
    ButtonStyle.DANGER: nord.mix(nord.NORD11, nord.NORD0, 0.2),
    ButtonStyle.TRANSPARENT: rl.BLANK,
    ButtonStyle.ACTION: nord.TEXT_MUTED,
    ButtonStyle.LIST_ACTION: nord.CONTROL_PRESSED,
    ButtonStyle.NO_EFFECT: nord.CONTROL,
    ButtonStyle.KEYBOARD: nord.CONTROL_PRESSED,
    ButtonStyle.FORGET_WIFI: nord.TEXT_MUTED,
    ButtonStyle.PILL: nord.CONTROL_PRESSED,
  }),
  (button.BUTTON_DISABLED_BACKGROUND_COLORS, {
    style: nord.CONTROL_DISABLED for style in ButtonStyle
    if style not in (ButtonStyle.TRANSPARENT, ButtonStyle.TRANSPARENT_WHITE_TEXT, ButtonStyle.TRANSPARENT_WHITE_BORDER)
  }),
  (button.BUTTON_DISABLED_TEXT_COLORS, {
    style: nord.TEXT_DISABLED for style in ButtonStyle if style != ButtonStyle.TRANSPARENT_WHITE_TEXT
  }),
  (augmented_road_view.BORDER_COLORS, {UIStatus.DISENGAGED: nord.NORD1}),
  (alert_renderer.ALERT_COLORS, {AlertStatus.normal: nord.alpha(nord.NORD0, 0xF1)}),
)


def missing_constants() -> list[str]:
  return [f"{owner.__name__}.{name}" for owner, colors in CONSTANTS for name in colors if not hasattr(owner, name)]


def apply_theme() -> None:
  # An upstream rename should cost a color, not the UI
  if missing := missing_constants():
    cloudlog.error(f"theme constants no longer exist: {missing}")

  for owner, colors in CONSTANTS:
    for name, color in colors.items():
      if hasattr(owner, name):
        setattr(owner, name, color)
  for table, colors in TABLES:
    table.update(colors)
  gui_app.background_color = nord.BACKGROUND
