import numpy as np
import raylib_nb as rl

from openpilot.system.ui.lib.polygon import draw_polygon

CLOUD_WIDTH = 180
ARC_STEPS = 48


def _circle(x: float, y: float, radius: float, start: float = 0, end: float = 360) -> np.ndarray:
  angle = np.radians(np.linspace(start, end, ARC_STEPS + 1))
  return np.column_stack((x + radius * np.cos(angle), y + radius * np.sin(angle)))


def _outline() -> np.ndarray:
  base = np.vstack((_circle(58, 31, 32, -90, 90), _circle(-58, 31, 32, 90, 270), [(58, -1)]))
  left, right = _circle(-32, -3, 36), _circle(18, -15, 48)
  # Retracing the way back to the base keeps the links between the shapes from enclosing any area
  return np.vstack((base, left, right, left[:1], base[:1]))


OUTLINE = _outline()


def draw_cloud(center: rl.Vector2, scale: float, color: rl.Color):
  # A polygon, because raylib's own circles have visible corners at the screen saver's sizes
  draw_polygon(rl.Rectangle(0, 0, 0, 0), OUTLINE * scale + (center.x, center.y), color)
