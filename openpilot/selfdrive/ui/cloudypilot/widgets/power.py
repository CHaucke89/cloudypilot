import raylib_nb as rl
from openpilot.selfdrive.ui.cloudypilot.widgets.card import ActionSheet, CARD_COLOR, CARD_PRESSED, confirm, draw_raised, sheet_button
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.widgets import Widget

ICON_RADIUS = 24
ICON_THICKNESS = 6
ICON_GAP_DEGREES = 40


def _confirm_param(prompt: str, confirm_text: str, param: str, danger: bool = False):
  confirm(prompt, confirm_text, lambda: ui_state.params.put_bool(param, True, block=True), danger)


class PowerButton(Widget):
  """A round button that opens the reboot and power off options."""
  def __init__(self):
    super().__init__()
    self._sheet = ActionSheet(lambda: tr("Power"), [[
      sheet_button(lambda: tr("Soft Reboot"), lambda: _confirm_param(tr("Are you sure you want to soft reboot?"), tr("Soft Reboot"), "DoSoftReboot")),
      sheet_button(lambda: tr("Reboot"), lambda: _confirm_param(tr("Are you sure you want to reboot?"), tr("Reboot"), "DoReboot")),
      sheet_button(lambda: tr("Power Off"), lambda: _confirm_param(tr("Are you sure you want to power off?"), tr("Power Off"), "DoShutdown", danger=True)),
    ]])
    self.set_click_callback(lambda: gui_app.push_widget(self._sheet))

  def _render(self, rect: rl.Rectangle):
    center = rl.Vector2(rect.x + rect.width / 2, rect.y + rect.height / 2)
    draw_raised(rect, rect.width / 2, CARD_PRESSED if self.is_pressed else CARD_COLOR)

    # raylib measures angles clockwise from the right, so -90 is the top
    rl.draw_ring(center, ICON_RADIUS - ICON_THICKNESS, ICON_RADIUS, -90 + ICON_GAP_DEGREES, 270 - ICON_GAP_DEGREES, 40, nord.theme.power_icon)
    stem = rl.Rectangle(center.x - ICON_THICKNESS / 2, center.y - ICON_RADIUS - 2, ICON_THICKNESS, ICON_RADIUS)
    rl.draw_rectangle_rounded(stem, 1.0, 8, nord.theme.power_icon)
