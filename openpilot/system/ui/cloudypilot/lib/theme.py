"""Recolors stock and sunnypilot widgets in Nord by overriding their module and class constants."""
from typing import Any

import raylib_nb as rl
from openpilot.common.swaglog import cloudlog
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.sunnypilot.widgets import download_status, list_view as list_view_sp, progress_bar
from openpilot.system.ui.widgets import button, confirm_dialog, label, list_view, network, option_dialog, scroller_tici, toggle
from openpilot.system.ui.widgets.button import ButtonStyle

type Constants = tuple[tuple[Any, dict[str, rl.Color]], ...]
type Tables = tuple[tuple[dict, dict], ...]

CONSTANTS: Constants = (
  (list_view, {
    "ITEM_TEXT_COLOR": nord.TEXT,
    "ITEM_TEXT_VALUE_COLOR": nord.TEXT_MUTED,
    "ITEM_DESC_TEXT_COLOR": nord.TEXT_MUTED,
  }),
  (toggle, {
    "ON_COLOR": nord.theme.accent,
    "OFF_COLOR": nord.NORD3,
    "KNOB_COLOR": nord.NORD6,
    "KNOB_ON_COLOR": nord.theme.on_accent,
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
  (label, {"FADE_COLOR": nord.BACKGROUND}),
  (progress_bar, {"FILL_COLOR": nord.theme.map_download}),
  (download_status, {"RAIL_COLOR": nord.CONTROL, "FILL_COLOR": nord.theme.progress, "TEXT_COLOR": nord.TEXT}),
)

TABLES: Tables = (
  (button.BUTTON_TEXT_COLOR, {
    ButtonStyle.NORMAL: nord.TEXT,
    ButtonStyle.PRIMARY: nord.theme.on_accent,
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
    ButtonStyle.PRIMARY: nord.theme.accent,
    ButtonStyle.DANGER: nord.theme.danger,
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
    ButtonStyle.DANGER: nord.DANGER_PRESSED,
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
)


def missing_constants(constants: Constants = CONSTANTS) -> list[str]:
  return [f"{owner.__name__}.{name}" for owner, colors in constants for name in colors if not hasattr(owner, name)]


def apply_colors(constants: Constants, tables: Tables) -> None:
  # An upstream rename should cost a color, not the UI
  if missing := missing_constants(constants):
    cloudlog.error(f"theme constants no longer exist: {missing}")

  for owner, colors in constants:
    for name, color in colors.items():
      if hasattr(owner, name):
        setattr(owner, name, color)
  for table, colors in tables:
    table.update(colors)


def apply_theme() -> None:
  apply_colors(CONSTANTS, TABLES)
  gui_app.background_color = nord.BACKGROUND
