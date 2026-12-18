import raylib_nb as rl
from openpilot.selfdrive.ui.ui_state import UIStatus, ui_state
from openpilot.selfdrive.ui.sunnypilot.onroad.augmented_road_view import AugmentedRoadViewSP, FADE_BANDS, FADE_HEIGHT


BORDER_COLORS_CP = {
  UIStatus.ENGAGED: rl.Color(0xE6, 0x29, 0x37, 0xFF),  # Red for engaged state
  UIStatus.LAT_ONLY: rl.Color(0xFF, 0xA5, 0x00, 0xFF),  # Orange for lateral only
  UIStatus.LONG_ONLY: rl.Color(0xFF, 0xFF, 0x00, 0xFF),  # Yellow for longitudinal only
}


class AugmentedRoadViewCP(AugmentedRoadViewSP):
  def update_fade_out_bottom_overlay(self, _content_rect):
    # Fade out bottom of overlays for looks (only when engaged), controlled independently of the steering arc
    fade_alpha = self._fade_alpha_filter.update(ui_state.status != UIStatus.DISENGAGED)
    if ui_state.torque_bar_fade and fade_alpha > 1e-2:
      h = _content_rect.height * FADE_HEIGHT
      y = _content_rect.y + _content_rect.height - h
      for f0, f1, a0, a1 in FADE_BANDS:
        y0, y1 = int(y + h * f0), int(y + h * f1)
        rl.draw_rectangle_gradient_v(int(_content_rect.x), y0, int(_content_rect.width), y1 - y0,
                                     rl.Color(0, 0, 0, int(a0 * fade_alpha)), rl.Color(0, 0, 0, int(a1 * fade_alpha)))
