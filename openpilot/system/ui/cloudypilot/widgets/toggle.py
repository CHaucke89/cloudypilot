import raylib_nb as rl

from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.cloudypilot.lib.lane_line import draw_lane_line, slide
from openpilot.system.ui.cloudypilot.lib.styles import style
from openpilot.system.ui.sunnypilot.widgets.toggle import ToggleSP


class ToggleCP(ToggleSP):
  def refresh(self):
    if self.param_key:
      self.set_state(self.params.get_bool(self.param_key))
      self._progress = self._target

  def update(self):
    self._progress = slide(self._progress, self._state)

  def _render(self, rect: rl.Rectangle):
    self.update()
    self._rect.y -= style.ITEM_PADDING / 2
    if self._enabled:
      off_line, off_ring, on = nord.TEXT_MUTED, nord.NORD6, nord.theme.accent
    else:
      off_line, off_ring, on = nord.CONTROL_PRESSED, nord.CONTROL_PRESSED, nord.ACCENT_DISABLED
    draw_lane_line(self._rect.x, self._rect.y + style.TOGGLE_BG_HEIGHT / 2, 1.0, self._progress, off_line, off_ring, on, nord.BACKGROUND)

    clicked = self._clicked
    self._clicked = False
    return clicked
