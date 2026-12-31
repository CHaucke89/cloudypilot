import math
import random
import time
from enum import IntEnum

import raylib_nb as rl

from openpilot.cloudypilot.common.screen_saver import ALWAYS_ON
from openpilot.common.params import Params
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.cloudypilot.widgets.screen_saver_scenes import (
  SCREEN_HEIGHT, CodeRain, DriftingClouds, RoadReplay, SteeringTrace, WanderingClock,
)
from openpilot.system.ui.lib.application import gui_app, FontWeight
from openpilot.system.ui.lib.text_measure import measure_text_cached
from openpilot.system.ui.sunnypilot.widgets.screen_saver import ScreenSaverSP
from openpilot.system.ui.widgets import Widget

TEXT_COLORS = (nord.theme.saver_name_1, nord.theme.saver_name_2, nord.theme.saver_name_3)

_text_texture_cache: dict[tuple[int, str, int], rl.RenderTexture] = {}


def _draw_text_pro(font: rl.Font, text: str, position: rl.Vector2, origin: rl.Vector2, rotation: float, font_size: int, color: rl.Color):
  """Stand-in for rl.draw_text_pro, which raylib_nb doesn't bind: draw the text once into a cached texture, then draw that rotated."""
  key = (font.texture.id, text, font_size)
  if key not in _text_texture_cache:
    size = measure_text_cached(font, text, font_size, 0)
    # drawing into a texture is slow on the CPU renderer, but this runs once per string
    rt = rl.load_render_texture(int(size.x) + 2, int(size.y) + 2)  # noqa: TID251
    rl.begin_texture_mode(rt)
    rl.clear_background(rl.BLANK)
    rl.draw_text_ex(font, text, rl.Vector2(0, 0), font_size, 0, rl.WHITE)
    rl.end_texture_mode()
    rl.set_texture_filter(rt.texture, rl.TextureFilter.TEXTURE_FILTER_BILINEAR)
    _text_texture_cache[key] = rt
  tex = _text_texture_cache[key].texture
  # render textures are stored bottom-up: flip the source rect
  rl.draw_texture_pro(tex, rl.Rectangle(0, 0, tex.width, -tex.height), rl.Rectangle(position.x, position.y, tex.width, tex.height),
                      origin, rotation, color)


class ScreenSaverAnimation(IntEnum):
  BOUNCE = 0
  DROP = 1
  BOUNCE_ROTATE = 2
  CLOUDS = 3
  ROAD = 4
  STEERING = 5
  CODE_RAIN = 6


SCENES = {
  ScreenSaverAnimation.CLOUDS: DriftingClouds,
  ScreenSaverAnimation.ROAD: RoadReplay,
  ScreenSaverAnimation.STEERING: SteeringTrace,
  ScreenSaverAnimation.CODE_RAIN: CodeRain,
}
# The clock stays above the road and the trace, where it's readable
TOP_CLOCK_SCENES = (ScreenSaverAnimation.ROAD, ScreenSaverAnimation.STEERING)
TOP_CLOCK_HEIGHT = 0.4
SMALL_CLOCK_SCALE = 0.7


class ScreenSaverCP(ScreenSaverSP):
  def __init__(self, params: Params | None = None):
    super().__init__(params)
    self.color = self._next_color()

    self.text = "cloudypilot"
    self.font_size = 50 if self._is_mici else 100
    self._animation = ScreenSaverAnimation.BOUNCE
    self._needs_new_drop = True
    self.rotation = 0.0
    self._rotation_speed = 45.0 if self._is_mici else 90.0
    self.always_on = False
    self._scene: DriftingClouds | RoadReplay | SteeringTrace | CodeRain | None = None
    self._clock: WanderingClock | None = None

  def initialize(self):
    super().initialize()
    self.always_on = self._screensaver_timeout == ALWAYS_ON
    self._animation = int(self._params.get("ScreenSaverAnimation", return_default=True))
    self._scene = self._clock = None
    if self._animation in SCENES:
      self._scene = SCENES[ScreenSaverAnimation(self._animation)]()
      if self._params.get_bool("ScreenSaverClock"):
        use_24h = self._params.get_bool("Clock24Hour") or self._params.get_bool("IsMetric")
        self._clock = WanderingClock(self._params.get("TimeZone", return_default=True), use_24h)

  def _next_color(self) -> rl.Color:
    return random.choice([color for color in TEXT_COLORS if color is not self.color])

  def _update_state(self):
    # Skip ScreenSaverSP's bounce-only motion; the animation is selected below
    Widget._update_state(self)

    self.font = gui_app.font(FontWeight.AUDIOWIDE)
    text_size = measure_text_cached(self.font, self.text, self.font_size, 0)
    self.logo_width = text_size.x
    self.logo_height = text_size.y

    if not self.always_on and self._start_time and time.monotonic() - self._start_time > self._screensaver_timeout:
      self._dismiss = True
      self._start_time = None

    if self._scene is not None:
      return

    dt = rl.get_frame_time()

    if self._animation in (ScreenSaverAnimation.BOUNCE, ScreenSaverAnimation.BOUNCE_ROTATE):
      self._update_bounce(dt)
      if self._animation == ScreenSaverAnimation.BOUNCE_ROTATE:
        self.rotation = (self.rotation + self._rotation_speed * dt) % 360
    else:
      self._update_drop(dt)

  def _update_bounce(self, dt: float):
    self.x += self.vx * dt
    self.y += self.vy * dt

    hit_x = hit_y = False

    if self._animation == ScreenSaverAnimation.BOUNCE_ROTATE:
      # For rotating text, use diagonal distance from center to corner to keep it fully on-screen
      half_diagonal = math.sqrt((self.logo_width / 2) ** 2 + (self.logo_height / 2) ** 2)
      center_x = self.x + self.logo_width / 2
      center_y = self.y + self.logo_height / 2

      if center_x + half_diagonal > self.rect.width:
        self.vx *= -1
        center_x = self.rect.width - half_diagonal
        hit_x = True
      elif center_x - half_diagonal < 0:
        self.vx *= -1
        center_x = half_diagonal
        hit_x = True

      if center_y + half_diagonal > self.rect.height:
        self.vy *= -1
        center_y = self.rect.height - half_diagonal
        hit_y = True
      elif center_y - half_diagonal < 0:
        self.vy *= -1
        center_y = half_diagonal
        hit_y = True

      # Convert back to top-left corner position
      self.x = center_x - self.logo_width / 2
      self.y = center_y - self.logo_height / 2
    else:
      # Regular bounce for non-rotating animations
      if self.x + self.logo_width > self.rect.width:
        self.vx *= -1
        self.x = self.rect.width - self.logo_width
        hit_x = True
      elif self.x < 0:
        self.vx *= -1
        self.x = 0
        hit_x = True

      if self.y + self.logo_height > self.rect.height:
        self.vy *= -1
        self.y = self.rect.height - self.logo_height
        hit_y = True
      elif self.y < 0:
        self.vy *= -1
        self.y = 0
        hit_y = True

    hit = hit_x or hit_y
    if hit and not self._hit_last_frame:
      self.color = self._next_color()
    self._hit_last_frame = hit

  def _update_drop(self, dt: float):
    if self._needs_new_drop:
      max_x = max(int(self.rect.width - self.logo_width), 0)
      self.x = float(random.randint(0, max_x))
      self.y = -self.logo_height
      self.color = self._next_color()
      self._needs_new_drop = False

    self.y += self.vy * dt

    if self.y > self.rect.height:
      self._needs_new_drop = True

  def _render(self, rect: rl.Rectangle):
    if self._scene is not None:
      self.set_rect(rect)
      rl.clear_background(rl.BLACK)
      self._scene.render(rect)
      if self._clock is not None:
        in_rain = self._animation == ScreenSaverAnimation.CODE_RAIN
        area, scale = rect, rect.height / SCREEN_HEIGHT
        if self._animation in TOP_CLOCK_SCENES:
          area = rl.Rectangle(rect.x, rect.y, rect.width, rect.height * TOP_CLOCK_HEIGHT)
          scale *= SMALL_CLOCK_SCALE
        elif in_rain:
          # Below the other clouds, and far enough from the edges for its own cloud
          area = rl.Rectangle(rect.x + 40 * scale, rect.y + 540 * scale, rect.width - 80 * scale, 520 * scale)
          scale *= SMALL_CLOCK_SCALE
        self._clock.render(area, scale, in_cloud=in_rain)
      return -1

    if self._animation != ScreenSaverAnimation.BOUNCE_ROTATE:
      return super()._render(rect)

    self.set_rect(rect)
    rl.clear_background(rl.BLACK)
    origin = rl.Vector2(self.logo_width / 2, self.logo_height / 2)
    center = rl.Vector2(int(self.x) + self.logo_width / 2, int(self.y) + self.logo_height / 2)
    _draw_text_pro(self.font, self.text, center, origin, self.rotation, self.font_size, self.color)
    return -1
