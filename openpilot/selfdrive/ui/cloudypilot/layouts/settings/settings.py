from enum import IntEnum

import raylib_nb as rl
from openpilot.selfdrive.ui.sunnypilot.layouts.settings import settings as SP
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.developer import DeveloperLayoutCP
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.device import DeviceLayoutCP
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.display import DisplayLayoutCP
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.models import ModelsLayoutCP
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.nav import TabList
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.personalize import PersonalizeLayout
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.software import SoftwareLayoutCP
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.steering import SteeringLayoutCP
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.visuals import VisualsLayoutCP
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app, FontWeight, MousePos
from openpilot.system.ui.lib.multilang import tr, tr_noop
from openpilot.system.ui.widgets.label import gui_label

PanelType = IntEnum(
  "PanelType",
  [es.name for es in SP.OP.PanelType] + ["PERSONALIZE"],
  start=0,
)
SP.OP.PanelType = PanelType  # type: ignore[assignment] # ty: ignore[invalid-assignment]

SECTIONS = (
  (tr_noop("System"), nord.theme.system_heading, nord.theme.system_section,
   (PanelType.DEVICE, PanelType.NETWORK, PanelType.BLUETOOTH, PanelType.SUNNYLINK, PanelType.SOFTWARE)),
  (tr_noop("Driving"), nord.theme.driving_heading, nord.theme.driving_section,
   (PanelType.TOGGLES, PanelType.MODELS, PanelType.STEERING, PanelType.CRUISE, PanelType.VEHICLE)),
  (tr_noop("Appearance"), nord.theme.appearance_heading, nord.theme.appearance_section,
   (PanelType.VISUALS, PanelType.DISPLAY, PanelType.PERSONALIZE)),
  (tr_noop("More"), nord.theme.more_heading, nord.theme.more_section,
   (PanelType.OSM, PanelType.TRIPS, PanelType.DEVELOPER)),
)

CLOSE_BTN_POS = (46, 34)
CLOSE_BTN_SIZE = 130
CLOSE_ICON_SCALE = 0.7
TITLE_FONT_SIZE = 60
TITLE_SPACING = 30
TABS_Y = 180
TABS_BOTTOM_MARGIN = 24


class SettingsLayoutCP(SP.SettingsLayoutSP):
  def __init__(self):
    super().__init__()

    self._panels.pop(PanelType.FIREHOSE, None)

    icon_overrides = {
      PanelType.NETWORK: "icons/wifi_strength_full.png",
      PanelType.SUNNYLINK: "icons/network.png",
    }

    for panel_type, icon in icon_overrides.items():
      panel_info = self._panels[panel_type]
      self._panels[panel_type] = SP.PanelInfo(panel_info.name, panel_info.instance, icon=icon)

    panel_overrides = {
      PanelType.DEVICE: DeviceLayoutCP,
      PanelType.DEVELOPER: DeveloperLayoutCP,
      PanelType.DISPLAY: DisplayLayoutCP,
      PanelType.MODELS: ModelsLayoutCP,
      PanelType.SOFTWARE: SoftwareLayoutCP,
      PanelType.STEERING: SteeringLayoutCP,
      PanelType.VISUALS: VisualsLayoutCP,
    }

    for panel_type, layout_cls in panel_overrides.items():
      panel_info = self._panels[panel_type]
      self._panels[panel_type] = SP.PanelInfo(panel_info.name, layout_cls(), icon=getattr(panel_info, "icon", ""))

    self._panels[PanelType.PERSONALIZE] = SP.PanelInfo(tr_noop("Personalize"), PersonalizeLayout(), icon="icons/menu.png")

    self._tabs = TabList(SP.OP.SIDEBAR_WIDTH, lambda: self._current_panel)
    for title, heading_color, color, panel_types in SECTIONS:
      self._tabs.add_section(title, heading_color)
      for panel_type in panel_types:
        self._add_tab(panel_type, color)

    # A panel that upstream adds later still gets a tab, at the end
    listed = {panel_type for *_, panel_types in SECTIONS for panel_type in panel_types}
    for panel_type in self._panels:
      if panel_type not in listed:
        self._add_tab(panel_type, SECTIONS[-1][2])

  def _add_tab(self, panel_type, color: rl.Color):
    info = self._panels[panel_type]
    self._tabs.add_tab(panel_type, info.name, getattr(info, "icon", ""), color, lambda: self.set_current_panel(panel_type))

  def _draw_sidebar(self, rect: rl.Rectangle):
    rl.draw_rectangle_rec(rect, nord.BACKGROUND)

    self._close_btn_rect = rl.Rectangle(rect.x + CLOSE_BTN_POS[0], rect.y + CLOSE_BTN_POS[1], CLOSE_BTN_SIZE, CLOSE_BTN_SIZE)
    pressed = rl.is_mouse_button_down(rl.MouseButton.MOUSE_BUTTON_LEFT) and rl.check_collision_point_rec(rl.get_mouse_position(), self._close_btn_rect)
    center = rl.Vector2(self._close_btn_rect.x + CLOSE_BTN_SIZE / 2, self._close_btn_rect.y + CLOSE_BTN_SIZE / 2)
    rl.draw_circle_v(center, CLOSE_BTN_SIZE / 2, nord.CONTROL if pressed else nord.SURFACE)
    icon_size = self._close_icon.width * CLOSE_ICON_SCALE
    rl.draw_texture_ex(self._close_icon, rl.Vector2(center.x - icon_size / 2, center.y - icon_size / 2), 0.0, CLOSE_ICON_SCALE, nord.NORD4)

    title_x = self._close_btn_rect.x + CLOSE_BTN_SIZE + TITLE_SPACING
    title_rect = rl.Rectangle(title_x, self._close_btn_rect.y, rect.x + rect.width - title_x, CLOSE_BTN_SIZE)
    gui_label(title_rect, tr("Settings"), TITLE_FONT_SIZE, nord.TEXT, FontWeight.SEMI_BOLD)

    self._tabs.render(rl.Rectangle(rect.x, rect.y + TABS_Y, rect.width, rect.height - TABS_Y - TABS_BOTTOM_MARGIN))

  def _handle_mouse_release(self, mouse_pos: MousePos) -> None:
    if self._close_callback and rl.check_collision_point_rec(rl.Vector2(mouse_pos.x, mouse_pos.y), self._close_btn_rect):
      self._close_callback()

  def show_event(self):
    super().show_event()
    self._tabs.show_selected(gui_app.height - TABS_Y - TABS_BOTTOM_MARGIN)
