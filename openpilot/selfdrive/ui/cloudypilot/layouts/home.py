import raylib_nb as rl
from openpilot.selfdrive.ui.sunnypilot.layouts.home import HomeLayoutSP, HomeLayoutState, HEAD_BUTTON_FONT_SIZE, SPACING
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app, FontWeight, TextAlignment
from openpilot.system.ui.lib.text_measure import measure_text_cached
from openpilot.system.ui.lib.multilang import tr, trn
from openpilot.system.ui.widgets.label import gui_label
from openpilot.selfdrive.ui.cloudypilot.widgets.current_model import ModelWidget
from openpilot.selfdrive.ui.cloudypilot.widgets.software import SoftwareWidget
from openpilot.selfdrive.ui.cloudypilot.widgets.device import DeviceWidget
from openpilot.selfdrive.ui.cloudypilot.widgets.quick_toggles import QuickTogglesWidget
from openpilot.selfdrive.ui.ui_state import ui_state

BRAND_FONT_SIZE = 48
BRAND_DESC_SPACING = 12


class HomeLayoutCP(HomeLayoutSP):
  def __init__(self):
    super().__init__()

    self._model_widget = ModelWidget()
    self._software_widget = SoftwareWidget()
    self._device_widget = DeviceWidget()
    self._quick_toggles_widget = QuickTogglesWidget()

  def _render_header(self):
    font = gui_app.font(FontWeight.MEDIUM)

    version_text_width = self.header_rect.width

    if self.update_available:
      version_text_width -= self.update_notif_rect.width

      highlight_color = nord.ACCENT if self.current_state == HomeLayoutState.UPDATE else nord.ACCENT_PRESSED
      rl.draw_rectangle_rounded(self.update_notif_rect, 0.3, 10, highlight_color)

      text = tr("UPDATE")
      text_size = measure_text_cached(font, text, HEAD_BUTTON_FONT_SIZE)
      text_x = self.update_notif_rect.x + (self.update_notif_rect.width - text_size.x) // 2
      text_y = self.update_notif_rect.y + (self.update_notif_rect.height - text_size.y) // 2
      rl.draw_text_ex(font, text, rl.Vector2(int(text_x), int(text_y)), HEAD_BUTTON_FONT_SIZE, 0, nord.TEXT)

    if self.alert_count > 0:
      version_text_width -= self.alert_notif_rect.width

      highlight_color = nord.NORD11 if self.current_state == HomeLayoutState.ALERTS else nord.mix(nord.NORD11, nord.NORD0, 0.2)
      rl.draw_rectangle_rounded(self.alert_notif_rect, 0.3, 10, highlight_color)

      alert_text = trn("{} ALERT", "{} ALERTS", self.alert_count).format(self.alert_count)
      text_size = measure_text_cached(font, alert_text, HEAD_BUTTON_FONT_SIZE)
      text_x = self.alert_notif_rect.x + (self.alert_notif_rect.width - text_size.x) // 2
      text_y = self.alert_notif_rect.y + (self.alert_notif_rect.height - text_size.y) // 2
      rl.draw_text_ex(font, alert_text, rl.Vector2(int(text_x), int(text_y)), HEAD_BUTTON_FONT_SIZE, 0, nord.TEXT)

    if self.update_available or self.alert_count > 0:
      version_text_width -= SPACING * 1.5

    version_right = self.header_rect.x + self.header_rect.width
    version_left = version_right - version_text_width

    brand = "cloudypilot"
    description = self.params.get("UpdaterCurrentDescription") or ""

    desc_width = 0
    if description:
      desc_size = measure_text_cached(gui_app.font(FontWeight.NORMAL), description, BRAND_FONT_SIZE)
      desc_width = desc_size.x
      desc_rect = rl.Rectangle(version_right - desc_width, self.header_rect.y, desc_width, self.header_rect.height)
      gui_label(desc_rect, description, BRAND_FONT_SIZE, nord.TEXT_MUTED, alignment=TextAlignment.RIGHT)

    brand_size = measure_text_cached(gui_app.font(FontWeight.AUDIOWIDE), brand, BRAND_FONT_SIZE)
    spacing = BRAND_DESC_SPACING if description else 0
    brand_x = version_right - desc_width - spacing - brand_size.x
    brand_rect = rl.Rectangle(max(version_left, brand_x), self.header_rect.y, brand_size.x, self.header_rect.height)
    gui_label(brand_rect, brand, BRAND_FONT_SIZE, nord.TEXT, font_weight=FontWeight.AUDIOWIDE)

  def _card_rects(self, column: rl.Rectangle) -> tuple[rl.Rectangle, rl.Rectangle]:
    """Split a column into two equal-height cards separated by SPACING."""
    card_height = (column.height - SPACING) / 2
    top = rl.Rectangle(column.x, column.y, column.width, card_height)
    bottom = rl.Rectangle(column.x, column.y + card_height + SPACING, column.width, card_height)
    return top, bottom

  def _render_left_column(self):
    model_rect, software_rect = self._card_rects(self.left_column_rect)
    self._model_widget.render(model_rect)
    self._software_widget.render(software_rect)

  def _render_right_column(self):
    # registration fills the whole column until paired
    if not ui_state.prime_state.is_paired():
      super()._render_right_column()
      return

    device_rect, toggles_rect = self._card_rects(self.right_column_rect)
    self._device_widget.render(device_rect)
    self._quick_toggles_widget.render(toggles_rect)
