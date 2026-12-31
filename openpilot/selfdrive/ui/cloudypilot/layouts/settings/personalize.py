from collections.abc import Callable
from openpilot.cloudypilot.common.themes import THEMES
from openpilot.selfdrive.ui.cloudypilot.layouts.sidebar import MAX_TILES
from openpilot.selfdrive.ui.cloudypilot.widgets.quick_toggles import MAX_QUICK_TOGGLES, QUICK_TOGGLES
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib.clock import TIME_ZONES
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import ListItemSP, button_item_sp, toggle_item_sp
from openpilot.system.ui.widgets import DialogResult, Widget
from openpilot.system.ui.widgets.option_dialog import MultiOptionDialog
from openpilot.system.ui.widgets.scroller_tici import Scroller


class CappedToggleGroup:
  def __init__(self, cap: int, cap_desc: Callable[[], str]):
    self._cap = cap
    self._cap_desc = cap_desc
    self.items: list[ListItemSP] = []

  def add(self, param: str, title: Callable[[], str], desc: Callable[[], str]) -> ListItemSP:
    item = toggle_item_sp(title=title, description=desc, param=param)
    # Set after construction since both callbacks need the item itself
    item.set_description(lambda: desc() if self._can_toggle(item) else desc() + "<br>" + self._cap_desc())
    item.action_item.set_enabled(lambda: self._can_toggle(item))
    self.items.append(item)
    return item

  def _can_toggle(self, item: ListItemSP) -> bool:
    # Items that are on stay enabled so they can always be turned off
    return item.action_item.get_state() or sum(i.action_item.get_state() for i in self.items) < self._cap


class PersonalizeLayout(Widget):
  def __init__(self):
    super().__init__()

    items = self._initialize_items()
    self._scroller = Scroller(items, line_separator=True, spacing=0)

  def _initialize_items(self):
    self._color_theme = button_item_sp(
      title=lambda: tr("Color Theme"),
      button_text=lambda: tr("CHANGE"),
      description=lambda: tr("The colors of the UI, the startup screen, and the Remote UI and Drives web pages. Driving alerts and the onroad border " +
                             "look the same in every theme."),
      callback=self._select_color_theme,
    )

    self._time_zone = button_item_sp(
      title=lambda: tr("Time Zone"),
      button_text=lambda: tr("CHANGE"),
      description=lambda: tr("The time zone for the home screen clock."),
      callback=self._select_time_zone,
    )

    clock_24h = toggle_item_sp(
      title=lambda: tr("24-Hour Clock"),
      description=lambda: tr("Show 24-hour time on the home screen and screen saver clocks. Metric units always use 24-hour time."),
      param="Clock24Hour",
    )

    network = toggle_item_sp(
      title=lambda: tr("Sidebar: Network"),
      description=lambda: tr("Show the signal strength and connection type in the sidebar."),
      param="SidebarShowNetwork",
    )
    network_ip = toggle_item_sp(
      title=lambda: tr("Sidebar: Network IP Address"),
      description=lambda: tr("Show the device's IP address instead of the signal strength when connected to Wi-Fi."),
      param="SidebarNetworkIP",
      enabled=lambda: network.action_item.get_state(),
    )

    reorder = ListItemSP(
      title=lambda: tr("> Reorder Sidebar Tiles <"),
      description=lambda: tr("While parked, hold a sidebar tile for half a second until it lifts, then drag it to a new spot."),
    )

    tiles = CappedToggleGroup(MAX_TILES, lambda: tr("The sidebar fits {} tiles. Turn one off to show this one.").format(MAX_TILES))
    tile_toggles = [
      ("SidebarShowTemp", lambda: tr("Sidebar: Temperature"), lambda: tr("Show the device temperature status in the sidebar.")),
      ("SidebarShowVehicle", lambda: tr("Sidebar: Vehicle"), lambda: tr("Show the vehicle (panda) connection status in the sidebar.")),
      ("SidebarShowConnect", lambda: tr("Sidebar: Connect"), lambda: tr("Show the comma connect status in the sidebar.")),
      ("SidebarShowSunnylink", lambda: tr("Sidebar: sunnylink"), lambda: tr("Show the sunnylink status in the sidebar.")),
      ("SidebarShowStorage", lambda: tr("Sidebar: Storage"), lambda: tr("Show the free storage space in the sidebar.")),
      ("SidebarShowGps", lambda: tr("Sidebar: GPS"), lambda: tr("Show the GPS fix and satellite count in the sidebar.")),
      ("SidebarShowBattery", lambda: tr("Sidebar: Car Battery"), lambda: tr("Show the car battery voltage in the sidebar.")),
      ("SidebarShowRemoteUI", lambda: tr("Sidebar: Remote UI"), lambda: tr("Show the number of connected Remote UI clients in the sidebar.")),
      ("SidebarShowUpdate", lambda: tr("Sidebar: Update"), lambda: tr("Show the software update status in the sidebar.")),
      ("SidebarShowLoad", lambda: tr("Sidebar: System Load"), lambda: tr("Show the CPU and memory usage in the sidebar.")),
    ]
    for param, title, desc in tile_toggles:
      tiles.add(param, title, desc)

    temp = tiles.items[0]
    temp_degrees = toggle_item_sp(
      title=lambda: tr("Sidebar: Temperature in Degrees"),
      description=lambda: tr("Show the device temperature in degrees instead of Good or High."),
      param="SidebarTempDegrees",
      enabled=lambda: temp.action_item.get_state(),
    )

    quick_toggles = CappedToggleGroup(MAX_QUICK_TOGGLES, lambda: tr("The home screen fits {} quick toggles. Turn one off to show this one.")
                                      .format(MAX_QUICK_TOGGLES))
    for qt in QUICK_TOGGLES:
      quick_toggles.add(qt.show_param, lambda qt=qt: tr("Quick Toggle: {}").format(qt.label()),
                        lambda qt=qt: tr("Show a tile for {} on the home screen.").format(qt.name()))

    return [self._color_theme, self._time_zone, clock_24h, reorder, network, network_ip, temp, temp_degrees, *tiles.items[1:], *quick_toggles.items]

  @staticmethod
  def _select_color_theme():
    def on_result(result: DialogResult):
      if result == DialogResult.CONFIRM:
        ui_state.color_theme = next(name for name, theme in THEMES.items() if theme.label == dialog.selection)
        ui_state.params.put("ColorTheme", ui_state.color_theme)

    dialog = MultiOptionDialog(tr("Color Theme"), [theme.label for theme in THEMES.values()], THEMES[ui_state.color_theme].label, callback=on_result)
    gui_app.push_widget(dialog)

  @staticmethod
  def _select_time_zone():
    def on_result(result: DialogResult):
      if result == DialogResult.CONFIRM:
        ui_state.time_zone = next(zone for zone, name in TIME_ZONES.items() if name == dialog.selection)
        ui_state.params.put("TimeZone", ui_state.time_zone)

    dialog = MultiOptionDialog(tr("Time Zone"), list(TIME_ZONES.values()), TIME_ZONES.get(ui_state.time_zone, ""), callback=on_result)
    gui_app.push_widget(dialog)

  def _update_state(self):
    self._color_theme.action_item.set_value(THEMES[ui_state.color_theme].label)
    self._time_zone.action_item.set_value(TIME_ZONES.get(ui_state.time_zone, ui_state.time_zone))

  def _render(self, rect):
    self._scroller.render(rect)

  def show_event(self):
    self._scroller.show_event()
