import raylib_nb as rl

from openpilot.system.ui.cloudypilot.lib import nord

WIDTH = 210
LINE_HEIGHT = 18
DASH_CENTERS = (-2, 62, 126, 190)
DASH_LENGTH = 40
CLOSED_DASH_LENGTH = 92
KNOB_RADIUS = 36
RING_WIDTH = 10
KNOB_GAP = 12
SLIDE_TIME = 0.25


def slide(progress: float, on: bool) -> float:
  step = rl.get_frame_time() / SLIDE_TIME
  return min(progress + step, 1.0) if on else max(progress - step, 0.0)

def draw_lane_line(x: float, center_y: float, scale: float, progress: float,
                   off_line: rl.Color, off_ring: rl.Color, on: rl.Color, background: rl.Color):
  t = progress * progress * (3 - 2 * progress)

  dash_length = DASH_LENGTH + (CLOSED_DASH_LENGTH - DASH_LENGTH) * t
  line_end = WIDTH - KNOB_RADIUS / 2 * t
  line_color = nord.mix(off_line, on, t)
  for dash_center in DASH_CENTERS:
    left = max(dash_center - dash_length / 2, 0)
    right = min(dash_center + dash_length / 2, line_end)
    dash = rl.Rectangle(x + left * scale, center_y - LINE_HEIGHT / 2 * scale, (right - left) * scale, LINE_HEIGHT * scale)
    rl.draw_rectangle_rounded(dash, 1.0, 10, line_color)

  knob = rl.Vector2(x + (KNOB_RADIUS + (WIDTH - 2 * KNOB_RADIUS) * t) * scale, center_y)
  rl.draw_circle_v(knob, (KNOB_RADIUS + KNOB_GAP * (1 - t)) * scale, background)
  rl.draw_circle_v(knob, KNOB_RADIUS * scale, nord.mix(off_ring, on, t))
  rl.draw_circle_v(knob, (KNOB_RADIUS - RING_WIDTH) * scale, nord.mix(background, on, t))
