import functools
import math
import random
import subprocess
import sys
import time
from importlib.resources import as_file

import numpy as np
import raylib_nb as rl

from openpilot.cloudypilot.system.drive_logs.cache import load_road
from openpilot.common.basedir import BASEDIR
from openpilot.common.time_helpers import system_time_valid
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.cloudypilot.lib.clock import format_date, format_time, local_now
from openpilot.system.ui.cloudypilot.lib.cloud import CLOUD_WIDTH, cloud_depth, draw_cloud
from openpilot.system.ui.lib.application import FONT_DIR, gui_app, FontWeight
from openpilot.system.ui.lib.polygon import Gradient, draw_polygon
from openpilot.system.ui.lib.text_measure import measure_text_cached

SCREEN_HEIGHT = 1080  # sizes and speeds below are for a screen this tall
CODE_CLOUD = nord.mix(rl.BLACK, nord.NORD3, 0.35)
SHADES = 24


class DriftingClouds:
  # count, size, speed in px/s, brightness; far to near
  LAYERS = ((5, 1.4, 16, 0.25), (3, 2.3, 34, 0.5), (2, 3.3, 62, 0.8))
  TOP, BOTTOM = 200, 880
  BOB_PX = 12

  def __init__(self):
    self._start_time = time.monotonic()
    self._clouds = []
    for count, size, speed, brightness in self.LAYERS:
      color = nord.mix(rl.BLACK, nord.NORD3, brightness)
      for i in range(count):
        self._clouds.append(((i + random.uniform(0, 0.5)) / count, random.uniform(self.TOP, self.BOTTOM), size, speed, color))

  def render(self, rect: rl.Rectangle):
    t = time.monotonic() - self._start_time
    scale = rect.height / SCREEN_HEIGHT
    width = rect.width / scale
    for offset, y, size, speed, color in self._clouds:
      span = width + CLOUD_WIDTH * size
      x = (offset * span + speed * t) % span - CLOUD_WIDTH * size / 2
      y += math.sin(0.4 * t + offset * math.tau) * self.BOB_PX
      draw_cloud(rl.Vector2(rect.x + x * scale, rect.y + y * scale), size * scale, color)


@functools.cache
def _code_font(size: int) -> rl.Font:
  with as_file(FONT_DIR) as fonts:
    return rl.load_font_ex((fonts / "NotoSansCJKjp-Regular.otf").as_posix(), size, [ord(char) for char in CodeRain.CHARS], len(CodeRain.CHARS))


class CodeRain:
  """Clouds made of code that rain it."""
  # Only some katakana, because the font is cut down to what the Japanese translation uses
  CHARS = "アイウエオカキクコシスセソタチテトナニヌネノフホマミムメモユラリルレロワン0123456789"
  COLUMN, ROW, FONT_SIZE = 36, 44, 46
  CHANGES_PER_S = 0.6
  # size, height, speed in px/s
  CLOUDS = ((2.7, 190, 15), (3.3, 230, 24), (2.4, 150, 31), (3.0, 215, 19))
  BOB_PX = 14
  EDGE_PX = 45  # over which the code fades out towards the edge of a cloud
  DROPS = 2  # at most, in each column
  SPEED = (6.0, 13.0)  # rows/s
  LENGTH = (7, 17)
  WAIT_S = 1.8
  FADE_S = 1.5

  def __init__(self):
    self._start_time = time.monotonic()
    self._rng = np.random.default_rng()
    self._chars = np.empty((0, 0), dtype=int)

  def _fill(self, rows: int, columns: int):
    self._chars = self._rng.integers(len(self.CHARS), size=(rows, columns))
    self._twinkle = self._rng.uniform(0, math.tau, (rows, columns))
    drops = (self.DROPS, columns)
    self._wait = self._rng.uniform(0, self.WAIT_S, drops)
    self._falling = np.zeros(drops, dtype=bool)
    self._head, self._top, self._speed, self._length = np.zeros((4, *drops))

  def _clouds(self, t: float, width: float) -> list[tuple[float, float, float]]:
    """Each cloud's position and size."""
    clouds = []
    for i, (size, height, speed) in enumerate(self.CLOUDS):
      span = width + CLOUD_WIDTH * size
      x = (i / len(self.CLOUDS) * span + speed * t) % span - CLOUD_WIDTH * size / 2
      clouds.append((x, height + self.BOB_PX * math.sin(0.3 * t + i), size))
    return clouds

  def _solid(self, clouds: list[tuple[float, float, float]]) -> np.ndarray:
    """How deep in a cloud each character is, 0 to 1."""
    rows, columns = self._chars.shape
    x, y = (np.arange(columns) + 0.5) * self.COLUMN, (np.arange(rows)[:, None] + 0.5) * self.ROW
    solid = np.zeros((rows, columns))
    for cloud_x, cloud_y, size in clouds:
      solid = np.maximum(solid, cloud_depth((x - cloud_x) / size, (y - cloud_y) / size) * size / self.EDGE_PX)
    return np.minimum(solid, 1.0)

  def _rain(self, dt: float, solid: np.ndarray) -> np.ndarray:
    """How bright the rain is at each character, 0 to 1, where only the front of a drop is 1."""
    rows = len(self._chars)
    self._head += self._speed * dt
    landed = self._falling & (self._head - self._length > rows)
    self._falling &= ~landed
    self._wait = np.where(landed, self._rng.uniform(0, self.WAIT_S, landed.shape), self._wait - dt)

    cloudy = solid > 0.5
    base = np.where(cloudy.any(axis=0), rows - np.argmax(cloudy[::-1], axis=0), -1)
    starting = ~self._falling & (self._wait <= 0) & (base >= 0)
    self._falling |= starting
    self._top = np.where(starting, base, self._top)
    self._head = np.where(starting, base, self._head)
    self._speed = np.where(starting, self._rng.uniform(*self.SPEED, starting.shape), self._speed)
    self._length = np.where(starting, self._rng.uniform(*self.LENGTH, starting.shape), self._length)

    row = np.arange(rows)[:, None, None]
    behind = np.floor(self._head) - row
    light = np.where(behind == 0, 1.0, np.maximum(0.95 * (1 - behind / np.maximum(self._length, 1)), 0.0))
    return np.where(self._falling & (behind >= 0) & (row >= self._top), light, 0.0).max(axis=1)

  def render(self, rect: rl.Rectangle):
    t = time.monotonic() - self._start_time
    dt = rl.get_frame_time()
    scale = rect.height / SCREEN_HEIGHT
    width = rect.width / scale
    shape = math.ceil(SCREEN_HEIGHT / self.ROW), math.ceil(width / self.COLUMN)
    if self._chars.shape != shape:
      self._fill(*shape)

    changed = self._rng.random(shape) < self.CHANGES_PER_S * dt
    self._chars = np.where(changed, self._rng.integers(len(self.CHARS), size=shape), self._chars)
    clouds = self._clouds(t, width)
    solid = self._solid(clouds)
    rain = self._rain(dt, solid)
    glow = solid * (0.5 + 0.25 * np.sin(1.3 * t + self._twinkle))

    fade = min(t / self.FADE_S, 1.0)
    size = round(self.FONT_SIZE * scale)
    font = _code_font(size)
    # The UI's own draw_text_ex swaps in another font for some languages, without these characters
    draw_text = getattr(rl, "_orig_draw_text_ex", rl.draw_text_ex)

    def draw(light: np.ndarray, colors: list[rl.Color]):
      shades = np.rint(light * (len(colors) - 1)).astype(int)
      rows, columns = np.nonzero(shades)
      for row, column, shade, char in zip(rows.tolist(), columns.tolist(), shades[rows, columns].tolist(), self._chars[rows, columns].tolist(), strict=True):
        position = rl.Vector2(rect.x + column * self.COLUMN * scale, rect.y + row * self.ROW * scale)
        draw_text(font, self.CHARS[char], position, size, 0, colors[shade])

    # Dark to light, then nearly white for the front of a drop
    rain_colors = [nord.alpha(nord.mix(nord.theme.rain_dark, nord.theme.rain_light, light), round(fade * round(255 * light ** 0.7)))
                   for light in np.linspace(0, 1, SHADES)]
    draw(np.where(solid < 0.5, rain, 0.0), [*rain_colors, nord.alpha(nord.NORD6, round(fade * 255))])
    for x, y, cloud_size in clouds:
      draw_cloud(rl.Vector2(rect.x + x * scale, rect.y + y * scale), cloud_size * scale, nord.mix(rl.BLACK, CODE_CLOUD, fade))
    draw(glow, [nord.alpha(nord.theme.rain_glow, round(fade * 255 * light)) for light in np.linspace(0, 1, SHADES)])


class LastDriveScene:
  """Draws the newest drive that has been read, while a worker looks for a newer one."""
  def __init__(self):
    self._drive: str | None = None
    self._load()
    self._worker: subprocess.Popen | None = subprocess.Popen([sys.executable, "-m", "openpilot.cloudypilot.system.drive_logs.worker", "road"],
                                                             cwd=BASEDIR)

  def _load(self):
    raise NotImplementedError

  def _update(self):
    if self._worker is not None and self._worker.poll() is not None:
      self._worker = None
      road = load_road()
      if road is not None and road["drive"] != self._drive:
        self._load()


class RoadReplay(LastDriveScene):
  AHEAD_M = 150.0
  STEP_M = 0.5
  NEAR_M = 1.8
  MAX_HEADING = 1.3  # past this the road leaves the side of the screen
  CAMERA_HEIGHT_M = 1.35
  FOCAL_PX = 1050
  HORIZON = 400
  # The view sways so that a straight road doesn't light the same pixels for minutes
  SWAY_X, SWAY_Y = 260, 35
  SWAY_X_S, SWAY_Y_S = 95, 70
  FADE_S = 1.5
  MIN_SPEED = 5.0

  PATH = (-0.85, 0.85)
  SOLID_LINES = ((-5.5, -5.35), (1.8, 1.95))
  DASHED_LINE = (-1.95, -1.8)
  DASH_M, DASH_EVERY_M = 5.0, 12.0

  def _load(self):
    road = load_road()
    self._drive = road["drive"] if road is not None else None
    if road is not None:
      self._speed, self._curvature = np.array(road["speed"]), np.array(road["curvature"])
      self._distance = np.arange(len(self._speed)) * road["step"]
    else:
      self._distance = np.arange(0.0, 6000.0, 5.0)
      self._speed = np.full(len(self._distance), 22.0)
      self._curvature = 0.0085 * np.sin(self._distance / 95) + 0.005 * np.sin(self._distance / 41 + 1)
    self._position = random.uniform(0, self._distance[-1] / 2)
    self._start_time = time.monotonic()

  def _update(self):
    super()._update()
    self._position += max(np.interp(self._position, self._distance, self._speed), self.MIN_SPEED) * rl.get_frame_time()
    if self._position + self.AHEAD_M > self._distance[-1]:
      self._position = 0.0
      self._start_time = time.monotonic()

  def render(self, rect: rl.Rectangle):
    self._update()
    t = time.monotonic() - self._start_time
    scale = rect.height / SCREEN_HEIGHT
    fade = min(t / self.FADE_S, 1.0)
    center_x = rect.width / 2 + self.SWAY_X * scale * math.sin(math.tau * t / self.SWAY_X_S)
    horizon = (self.HORIZON + self.SWAY_Y * math.sin(math.tau * t / self.SWAY_Y_S)) * scale

    ahead = np.arange(0, self.AHEAD_M, self.STEP_M)
    heading = np.cumsum(np.interp(self._position + ahead, self._distance, self._curvature)) * self.STEP_M
    turned_away = np.flatnonzero(np.abs(heading) > self.MAX_HEADING)
    if len(turned_away):
      ahead, heading = ahead[:turned_away[0]], heading[:turned_away[0]]
    x = np.cumsum(np.sin(heading)) * self.STEP_M
    z = np.cumsum(np.cos(heading)) * self.STEP_M + self.NEAR_M - self.STEP_M

    def edge(at: np.ndarray, side: float) -> np.ndarray:
      h = np.interp(at, ahead, heading)
      depth = np.maximum(np.interp(at, ahead, z) - side * np.sin(h), self.NEAR_M / 2)
      across = np.interp(at, ahead, x) + side * np.cos(h)
      return np.column_stack((rect.x + center_x + self.FOCAL_PX * scale * across / depth,
                              rect.y + horizon + self.FOCAL_PX * scale * self.CAMERA_HEIGHT_M / depth))

    def band(at: np.ndarray, sides: tuple[float, float], gradient: Gradient):
      draw_polygon(rect, np.vstack((edge(at, sides[0]), edge(at, sides[1])[::-1])), gradient=gradient)

    def gradient(near: rl.Color, middle: rl.Color) -> Gradient:
      top = 1 - horizon / rect.height
      colors = [nord.alpha(near, round(near.a * fade)), nord.alpha(middle, round(middle.a * fade)), nord.alpha(middle, 0)]
      return Gradient(start=(0.0, 1.0), end=(0.0, 0.0), colors=colors, stops=[0.0, top * 0.7, top])

    band(ahead, self.PATH, gradient(nord.alpha(nord.theme.road_near, 200), nord.alpha(nord.theme.road_far, 100)))
    line = gradient(nord.NORD4, nord.alpha(nord.NORD4, 90))
    for sides in self.SOLID_LINES:
      band(ahead, sides, line)
    first = -(self._position % self.DASH_EVERY_M)
    for start in np.arange(first, ahead[-1], self.DASH_EVERY_M):
      near, far = max(start, 0.0), min(start + self.DASH_M, ahead[-1])
      if far > near:
        band(np.linspace(near, far, 4), self.DASHED_LINE, line)


class SteeringTrace(LastDriveScene):
  PLAYBACK = 2.0  # real steering is slow enough to look flat at its own pace
  PX_PER_S = 95
  STEP_S = 0.05
  CENTER, AMPLITUDE = 700, 230  # leaves the top free for the clock
  HEAD = 0.86  # where the newest point is, as a part of the width
  # The trace sways so that a straight drive doesn't light the same pixels for minutes
  SWAY_X, SWAY_Y = 120, 40
  SWAY_X_S, SWAY_Y_S = 95, 70
  FADE_S = 1.5
  MIN_SCALE = 1.0  # m/s^2, so that a straight drive isn't magnified into noise
  LIMIT = 1.25  # sharper turns than this level off instead of leaving the screen
  REQUESTED_PX, ACTUAL_PX = 6, 9

  def _load(self):
    road = load_road()
    self._drive = road["drive"] if road is not None else None
    if road is not None:
      steering = road["steering"]
      # Requested is None, so nan here, while steering is off
      self._requested, self._actual = (self._smooth(np.array(steering[name], dtype=float)) for name in ("requested", "actual"))
      self._time = np.arange(len(self._actual)) * steering["step"]
    else:
      self._time = np.arange(0.0, 600.0, 0.1)
      self._requested, self._actual = (0.45 * np.sin(0.7 * t) + 0.25 * np.sin(1.9 * t + 1) + 0.3 * np.sin(0.23 * t)
                                       for t in (self._time, self._time - 0.22))
    self._scale = max(np.percentile(np.abs(self._actual), 95), self.MIN_SCALE)
    self._position = random.uniform(0, self._time[-1] / 2)
    self._start_time = time.monotonic()

  def _update(self):
    super()._update()
    self._position += self.PLAYBACK * rl.get_frame_time()
    if self._position > self._time[-1]:
      self._position = 0.0
      self._start_time = time.monotonic()

  def render(self, rect: rl.Rectangle):
    self._update()
    t = time.monotonic() - self._start_time
    scale = rect.height / SCREEN_HEIGHT
    fade = min(t / self.FADE_S, 1.0)
    head = rect.width * self.HEAD + self.SWAY_X * scale * math.sin(math.tau * t / self.SWAY_X_S)
    center = rect.y + (self.CENTER + self.SWAY_Y * math.sin(math.tau * t / self.SWAY_Y_S)) * scale
    rl.draw_rectangle_rec(rl.Rectangle(rect.x, center - scale, rect.width, 2 * scale), nord.alpha(nord.NORD1, round(255 * fade)))

    # Points stay on the same moments of the drive as they scroll, so that bends don't shimmer
    first = math.ceil(max(self._position - head / (self.PX_PER_S * scale), 0.0) / self.STEP_S)
    # Two points in the same place have no direction, so the last step ends short of the head
    at = np.append(np.arange(first, self._position / self.STEP_S - 0.1) * self.STEP_S, self._position)
    x = rect.x + head - (self._position - at) * self.PX_PER_S * scale

    for values, color, width in ((self._requested, nord.theme.steering_requested, self.REQUESTED_PX),
                                 (self._actual, nord.theme.steering_actual, self.ACTUAL_PX)):
      level = self.LIMIT * np.tanh(np.interp(at, self._time, values) / self._scale / self.LIMIT)
      points = np.column_stack((x, center - level * self.AMPLITUDE * scale))
      bright = nord.alpha(color, round(255 * fade))
      gradient = Gradient(start=(head / rect.width, 0.0), end=(0.0, 0.0), colors=[nord.alpha(color, 0), bright], stops=[0.0, 0.75])
      drawn = np.flatnonzero(~np.isnan(level))
      for run in np.split(drawn, np.flatnonzero(np.diff(drawn) > 1) + 1):
        if len(run) > 1:
          draw_polygon(rect, self._ribbon(points[run], width * scale), gradient=gradient)
      if not np.isnan(level[-1]):
        angle = np.linspace(0, math.tau, 32, endpoint=False)
        draw_polygon(rect, points[-1] + width * 1.8 * scale * np.column_stack((np.cos(angle), np.sin(angle))), color=bright)

  @staticmethod
  def _smooth(values: np.ndarray) -> np.ndarray:
    """Rounds off the steps of a 10 Hz log, without spreading nan."""
    kernel = np.hanning(9)[1:-1]
    logged = ~np.isnan(values)
    total = np.convolve(np.where(logged, values, 0.0), kernel, "same")
    return np.where(logged, total / np.maximum(np.convolve(logged, kernel, "same"), 1e-6), np.nan)

  @staticmethod
  def _ribbon(points: np.ndarray, width: float) -> np.ndarray:
    along = np.gradient(points, axis=0)
    across = np.column_stack((-along[:, 1], along[:, 0])) * (width / 2 / np.linalg.norm(along, axis=1, keepdims=True))
    return np.vstack((points + across, (points - across)[::-1]))


class WanderingClock:
  MOVE_EVERY_S = 60
  FADE_S = 1.2
  TIME_SIZE, DATE_SIZE = 280, 58
  MARGIN = 60
  CLOUD_SIZE = 5.5
  CLOUD_OPACITY = 0.6  # lets some of the rain through

  def __init__(self, time_zone: str, use_24h: bool):
    self._time_zone, self._use_24h = time_zone, use_24h
    self._start_time = time.monotonic()
    self._spot_index = -1
    self._spot = (0.0, 0.0)

  def render(self, rect: rl.Rectangle, scale: float, in_cloud: bool = False):
    if not system_time_valid():
      return

    index, t = divmod(time.monotonic() - self._start_time, self.MOVE_EVERY_S)
    if index != self._spot_index:
      self._spot_index = index
      self._spot = (random.random(), random.random())
    alpha = round(255 * min(t / self.FADE_S, (self.MOVE_EVERY_S - t) / self.FADE_S, 1.0))

    now = local_now(self._time_zone)
    font = gui_app.font(FontWeight.MEDIUM)
    lines = [(format_time(now, self._use_24h), round(self.TIME_SIZE * scale), nord.NORD4),
             (format_date(now), round(self.DATE_SIZE * scale), nord.theme.saver_date)]
    sizes = [measure_text_cached(font, text, size, 0) for text, size, _ in lines]
    margin = self.MARGIN * scale
    block_width, block_height = max(size.x for size in sizes), sum(size.y for size in sizes)
    x = rect.x + margin + self._spot[0] * max(rect.width - 2 * margin - block_width, 0)
    y = rect.y + margin + self._spot[1] * max(rect.height - 2 * margin - block_height, 0)
    if in_cloud:
      # Lower than the cloud's middle, where it's widest
      center = rl.Vector2(x + block_width / 2, y + block_height / 2 - 18 * self.CLOUD_SIZE * scale)
      draw_cloud(center, self.CLOUD_SIZE * scale, nord.alpha(CODE_CLOUD, round(alpha * self.CLOUD_OPACITY)))
    for (text, font_size, color), size in zip(lines, sizes, strict=True):
      indent = (block_width - size.x) / 2 if in_cloud else 0
      rl.draw_text_ex(font, text, rl.Vector2(x + indent, y), font_size, 0, nord.alpha(color, alpha))
      y += size.y
