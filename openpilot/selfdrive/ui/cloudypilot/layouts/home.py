import raylib_nb as rl
from openpilot.selfdrive.ui.sunnypilot.layouts.home import HomeLayoutSP, HomeLayoutState, HEAD_BUTTON_FONT_SIZE, SPACING
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app, FontWeight, TextAlignment
from openpilot.system.ui.lib.text_measure import measure_text_cached
from openpilot.system.ui.lib.multilang import tr, trn
from openpilot.system.ui.widgets.label import gui_label
from openpilot.selfdrive.ui.cloudypilot.widgets.card import CARD_COLOR, draw_raised, draw_shadow
from openpilot.selfdrive.ui.cloudypilot.widgets.clock import ClockWidget
from openpilot.selfdrive.ui.cloudypilot.widgets.current_model import ModelWidget
from openpilot.selfdrive.ui.cloudypilot.widgets.power import PowerButton
from openpilot.selfdrive.ui.cloudypilot.widgets.quick_toggles import QuickTogglesWidget
from openpilot.selfdrive.ui.cloudypilot.widgets.software import SoftwareWidget, install_sheet
from openpilot.selfdrive.ui.cloudypilot.widgets.status import current_status
from openpilot.selfdrive.ui.cloudypilot.widgets.wordmark import draw_wordmark
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.selfdrive.ui.widgets.offroad_alerts import ActionButton

BRAND_SPACING = 40
CARD_SPACING = 28

CLOCK_Y = 28
CLOCK_WIDTH = 800
POWER_BUTTON_Y = 48
POWER_BUTTON_SIZE = 150
PILL_Y = 246
PILL_HEIGHT = 88
PILL_PADDING = 44
PILL_DOT_RADIUS = 9
PILL_DOT_SPACING = 22
CARDS_Y = 372
CARD_HEIGHT = 372
SETUP_CARD_RADIUS = 10


class HomeLayoutCP(HomeLayoutSP):
  def __init__(self):
    super().__init__()

    self._clock = ClockWidget()
    self._power_button = PowerButton()
    self._model_widget = ModelWidget()
    self._software_widget = SoftwareWidget()
    self._quick_toggles_widget = QuickTogglesWidget()
    self._status = ("", nord.TEXT)

    self._install_sheet = install_sheet()
    self.update_alert.reboot_btn = ActionButton(lambda: tr("Install Update"), min_width=600)
    self.update_alert.reboot_btn.set_click_callback(lambda: gui_app.push_widget(self._install_sheet))

  @staticmethod
  def _pill_width(text: str) -> float:
    text_w = measure_text_cached(gui_app.font(FontWeight.MEDIUM), text, HEAD_BUTTON_FONT_SIZE).x
    return text_w + 2 * PILL_PADDING + 2 * PILL_DOT_RADIUS + PILL_DOT_SPACING

  def _update_state(self):
    super()._update_state()
    if self.current_state != HomeLayoutState.HOME:
      self.update_notif_rect = rl.Rectangle(self.header_rect.x, self.header_rect.y, 200, self.header_rect.height - 10)
      alert_x = self.header_rect.x + (220 if self.update_available else 0)
      self.alert_notif_rect = rl.Rectangle(alert_x, self.header_rect.y, 220, self.header_rect.height - 10)
      return

    # The stock tap handling opens the alerts and update views from these two rects
    self._status = current_status(self.alert_count)
    right = self.header_rect.x + self.header_rect.width
    status_w = self._pill_width(self._status[0])
    update_w = self._pill_width(tr("Update ready"))
    self.alert_notif_rect = rl.Rectangle(right - status_w, self._rect.y + PILL_Y, status_w, PILL_HEIGHT)
    self.update_notif_rect = rl.Rectangle(self.alert_notif_rect.x - SPACING - update_w, self._rect.y + PILL_Y, update_w, PILL_HEIGHT)

  def _render_header(self):
    if self.current_state == HomeLayoutState.HOME:
      self._render_dashboard_header()
      return

    if self.update_available:
      selected = self.current_state == HomeLayoutState.UPDATE
      self._render_tab(self.update_notif_rect, tr("UPDATE"), nord.theme.accent if selected else nord.ACCENT_PRESSED, nord.theme.on_accent)
    if self.alert_count > 0:
      selected = self.current_state == HomeLayoutState.ALERTS
      text = trn("{} ALERT", "{} ALERTS", self.alert_count).format(self.alert_count)
      self._render_tab(self.alert_notif_rect, text, nord.theme.danger if selected else nord.DANGER_PRESSED, nord.TEXT)
    draw_wordmark(self.header_rect)

  def _render_dashboard_header(self):
    header = self.header_rect
    self._clock.render(rl.Rectangle(header.x, self._rect.y + CLOCK_Y, CLOCK_WIDTH, PILL_Y - CLOCK_Y))

    power_x = header.x + header.width - POWER_BUTTON_SIZE
    self._power_button.render(rl.Rectangle(power_x, self._rect.y + POWER_BUTTON_Y, POWER_BUTTON_SIZE, POWER_BUTTON_SIZE))
    brand_rect = rl.Rectangle(header.x, self._rect.y + POWER_BUTTON_Y, header.width - POWER_BUTTON_SIZE - BRAND_SPACING, POWER_BUTTON_SIZE)
    draw_wordmark(brand_rect)

    self._render_pill(self.alert_notif_rect, *self._status)
    if self.update_available:
      self._render_pill(self.update_notif_rect, tr("Update ready"), nord.theme.progress)

  @staticmethod
  def _render_tab(rect: rl.Rectangle, text: str, color: rl.Color, text_color: rl.Color):
    rl.draw_rectangle_rounded(rect, 0.3, 10, color)
    gui_label(rect, text, HEAD_BUTTON_FONT_SIZE, text_color, FontWeight.MEDIUM, TextAlignment.CENTER)

  @staticmethod
  def _render_pill(rect: rl.Rectangle, text: str, dot_color: rl.Color):
    draw_raised(rect, PILL_HEIGHT / 2, CARD_COLOR)
    rl.draw_circle_v(rl.Vector2(rect.x + PILL_PADDING + PILL_DOT_RADIUS, rect.y + rect.height / 2), PILL_DOT_RADIUS, dot_color)
    text_rect = rl.Rectangle(rect.x, rect.y, rect.width - PILL_PADDING, rect.height)
    gui_label(text_rect, text, HEAD_BUTTON_FONT_SIZE, nord.TEXT, FontWeight.MEDIUM, TextAlignment.RIGHT)

  def _render_home_content(self):
    x, y = self.content_rect.x, self._rect.y + CARDS_Y
    height = self.content_rect.y + self.content_rect.height - y
    half_w = (self.content_rect.width - CARD_SPACING) / 2
    right_x = x + half_w + CARD_SPACING

    # Pairing takes the right half until it's done
    if not ui_state.prime_state.is_paired():
      half_h = (height - CARD_SPACING) / 2
      self._model_widget.render(rl.Rectangle(x, y, half_w, half_h))
      self._software_widget.render(rl.Rectangle(x, y + half_h + CARD_SPACING, half_w, half_h))
      setup_rect = rl.Rectangle(right_x, y, half_w, height)
      draw_shadow(setup_rect, SETUP_CARD_RADIUS)
      self._setup_widget.render(setup_rect)
      return

    self._model_widget.render(rl.Rectangle(x, y, half_w, CARD_HEIGHT))
    self._software_widget.render(rl.Rectangle(right_x, y, half_w, CARD_HEIGHT))
    tiles_y = y + CARD_HEIGHT + CARD_SPACING
    self._quick_toggles_widget.render(rl.Rectangle(x, tiles_y, self.content_rect.width, y + height - tiles_y))
