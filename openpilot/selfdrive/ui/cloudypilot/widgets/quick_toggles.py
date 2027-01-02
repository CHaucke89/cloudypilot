import raylib_nb as rl
from collections.abc import Callable
from typing import NamedTuple
from openpilot.selfdrive.ui.cloudypilot.widgets.card import CARD_COLOR, CARD_PRESSED, CARD_RADIUS, draw_raised, fit_label
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.cloudypilot.lib.lane_line import KNOB_RADIUS, draw_lane_line, slide
from openpilot.system.ui.lib.application import FontWeight, FONT_SCALE
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.widgets import Widget

MAX_QUICK_TOGGLES = 3
TILE_SPACING = 28
TILE_PADDING = 40
LABEL_FONT_SIZE = 44
STATE_FONT_SIZE = 36
SWITCH_SCALE = 0.6


def _icbm_available() -> bool:
  # mirrors the Cruise panel: ICBM only applies when the car supports it and cloudypilot isn't doing longitudinal
  cp_sp = ui_state.CP_SP
  return cp_sp is not None and cp_sp.intelligentCruiseButtonManagementAvailable and not ui_state.has_longitudinal_control


def _scc_available() -> bool:
  # mirrors the Cruise panel: Smart Cruise Control needs cloudypilot longitudinal or ICBM
  return ui_state.CP is not None and (ui_state.has_longitudinal_control or ui_state.has_icbm)


class QuickToggle(NamedTuple):
  show_param: str
  param: str
  label: Callable[[], str]
  name: Callable[[], str]
  available: Callable[[], bool] = lambda: True
  needs_restart: bool = False


QUICK_TOGGLES = (
  QuickToggle("QuickToggleShowCloudypilot", "OpenpilotEnabledToggle", lambda: tr("cloudypilot"), lambda: tr("Enable cloudypilot"),
              needs_restart=True),
  QuickToggle("QuickToggleShowRemoteUI", "EnableRemoteUI", lambda: tr("Remote UI"), lambda: tr("Remote UI")),
  QuickToggle("QuickToggleShowICBM", "IntelligentCruiseButtonManagement", lambda: tr("ICBM"),
              lambda: tr("Intelligent Cruise Button Management"), available=_icbm_available),
  QuickToggle("QuickToggleShowMads", "Mads", lambda: tr("MADS"), lambda: tr("Modular Assistive Driving System"), available=ui_state.is_offroad),
  QuickToggle("QuickToggleShowSCCVision", "SmartCruiseControlVision", lambda: tr("SCC Vision"), lambda: tr("Smart Cruise Control - Vision"),
              available=_scc_available),
  QuickToggle("QuickToggleShowSCCMap", "SmartCruiseControlMap", lambda: tr("SCC Map"), lambda: tr("Smart Cruise Control - Map"),
              available=_scc_available),
  QuickToggle("QuickToggleShowDisengageOnGas", "DisengageOnAccelerator", lambda: tr("Disengage on Gas"),
              lambda: tr("Disengage on Accelerator Pedal")),
  QuickToggle("QuickToggleShowLDW", "IsLdwEnabled", lambda: tr("Lane Departure"), lambda: tr("Lane Departure Warnings")),
  QuickToggle("QuickToggleShowAlwaysOnDM", "AlwaysOnDM", lambda: tr("Always-On DM"), lambda: tr("Always-On Driver Monitoring")),
  QuickToggle("QuickToggleShowRecordFront", "RecordFront", lambda: tr("Driver Camera"), lambda: tr("Record and Upload Driver Camera"),
              needs_restart=True),
  QuickToggle("QuickToggleShowRecordAudio", "RecordAudio", lambda: tr("Record Audio"), lambda: tr("Record and Upload Microphone Audio"),
              needs_restart=True),
  QuickToggle("QuickToggleShowMetric", "IsMetric", lambda: tr("Metric Units"), lambda: tr("Use Metric System")),
)


ALWAYS_OFFROAD = QuickToggle("", "OffroadMode", lambda: tr("Always Offroad"), lambda: tr("Always Offroad"))


class ToggleTile(Widget):
  """A tile that fills with color while its setting is on."""
  def __init__(self, toggle: QuickToggle):
    super().__init__()
    self._toggle = toggle
    self._progress: float | None = None
    self.set_enabled(toggle.available)
    self.set_click_callback(self._on_click)

  def _on_click(self):
    params = ui_state.params
    params.put_bool(self._toggle.param, not params.get_bool(self._toggle.param), block=True)
    if self._toggle.needs_restart:
      params.put_bool("OnroadCycleRequested", True, block=True)

  def _render(self, rect: rl.Rectangle):
    available = self.enabled
    on = available and ui_state.params.get_bool(self._toggle.param)

    if on:
      background, label_color, state_color = nord.ACCENT_PRESSED if self.is_pressed else nord.theme.accent, nord.theme.on_accent, nord.theme.on_accent
    elif available:
      background, label_color, state_color = CARD_PRESSED if self.is_pressed else CARD_COLOR, nord.TEXT, nord.TEXT_MUTED
    else:
      background, label_color, state_color = CARD_COLOR, nord.TEXT_DISABLED, nord.TEXT_DISABLED
    draw_raised(rect, CARD_RADIUS, background)

    x = rect.x + TILE_PADDING
    w = rect.width - 2 * TILE_PADDING
    # The first frame shows the setting as it is, without sliding there
    self._progress = float(on) if self._progress is None else slide(self._progress, on)
    if on:
      switch_colors = nord.theme.on_accent, nord.theme.on_accent, nord.theme.on_accent
    elif available:
      switch_colors = nord.TEXT_MUTED, nord.NORD6, nord.theme.accent
    else:
      switch_colors = nord.TEXT_DISABLED, nord.TEXT_DISABLED, nord.TEXT_DISABLED
    draw_lane_line(x, rect.y + TILE_PADDING + KNOB_RADIUS * SWITCH_SCALE, SWITCH_SCALE, self._progress, *switch_colors, background)

    state = tr("Unavailable") if not available else tr("On") if on else tr("Off")
    state_h = STATE_FONT_SIZE * FONT_SCALE
    label_h = LABEL_FONT_SIZE * FONT_SCALE
    y = rect.y + rect.height - TILE_PADDING + 6 - state_h
    fit_label(rl.Rectangle(x, y, w, state_h), state, STATE_FONT_SIZE, state_color)
    fit_label(rl.Rectangle(x, y - label_h, w, label_h), self._toggle.label(), LABEL_FONT_SIZE, label_color, FontWeight.SEMI_BOLD)


class QuickTogglesWidget(Widget):
  def __init__(self):
    super().__init__()
    self._tiles = [(qt, ToggleTile(qt)) for qt in QUICK_TOGGLES]
    self._offroad_tile = ToggleTile(ALWAYS_OFFROAD)

  def _render(self, rect: rl.Rectangle):
    # Personalize enforces the cap, but params can also be set from outside it
    tiles = [tile for qt, tile in self._tiles if qt.show_param in ui_state.quick_toggles_shown][:MAX_QUICK_TOGGLES]
    tiles.append(self._offroad_tile)

    tile_w = (rect.width - TILE_SPACING * (len(tiles) - 1)) / len(tiles)
    for i, tile in enumerate(tiles):
      tile.render(rl.Rectangle(rect.x + i * (tile_w + TILE_SPACING), rect.y, tile_w, rect.height))
