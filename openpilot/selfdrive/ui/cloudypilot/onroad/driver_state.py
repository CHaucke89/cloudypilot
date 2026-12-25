import raylib_nb as rl

from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.selfdrive.ui.onroad.driver_state import BTN_SIZE
from openpilot.selfdrive.ui.sunnypilot.onroad.driver_state import DriverStateRendererSP
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.application import MousePos, gui_app

FADED_OPACITY = 0.3
FADE_TIME_CONSTANT = 0.15  # seconds


class DriverStateRendererCP(DriverStateRendererSP):
  def __init__(self):
    super().__init__()
    self._faded = ui_state.params.get_bool("DriverIconFaded")
    self.opacity_scale = self._target_opacity
    self._opacity_filter = FirstOrderFilter(self.opacity_scale, FADE_TIME_CONSTANT, 1 / gui_app.target_fps)

  @property
  def _target_opacity(self) -> float:
    return FADED_OPACITY if self._faded else 1.0

  @property
  def _hit_rect(self) -> rl.Rectangle:
    # self._rect is the whole camera view, so without this a tap anywhere would count
    return rl.Rectangle(self.position_x - BTN_SIZE / 2, self.position_y - BTN_SIZE / 2, BTN_SIZE, BTN_SIZE)

  def is_tap_target(self, pos: MousePos) -> bool:
    return self.is_visible and rl.check_collision_point_rec(rl.Vector2(pos.x, pos.y), self._hit_rect)

  def _update_opacity(self) -> None:
    self.opacity_scale = self._opacity_filter.update(self._target_opacity)

  def _update_state(self):
    super()._update_state()
    self._update_opacity()

  def _handle_mouse_release(self, mouse_pos: MousePos) -> None:
    super()._handle_mouse_release(mouse_pos)
    self._faded = not self._faded
    ui_state.params.put_bool("DriverIconFaded", self._faded)
