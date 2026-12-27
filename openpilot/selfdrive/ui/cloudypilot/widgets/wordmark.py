import raylib_nb as rl
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.cloudypilot.lib.cloud import CLOUD_WIDTH, OUTLINE, draw_cloud
from openpilot.system.ui.lib.application import gui_app, FontWeight, FONT_SCALE
from openpilot.system.ui.lib.text_measure import measure_text_cached

FONT_SIZE = 60
LETTER_SPACING = -1
ACCENT = nord.NORD8

# Fractions of FONT_SIZE, from Inter's metrics
BASELINE = 0.994
X_HEIGHT = 0.56

# A little taller than the letters, or the cloud's narrow top makes it look small beside them
CLOUD_HEIGHT = 1.12 * X_HEIGHT * FONT_SIZE
CLOUD_SCALE = CLOUD_HEIGHT / float(OUTLINE[:, 1].max() - OUTLINE[:, 1].min())
CLOUD_MARGIN = 4


def draw_wordmark(rect: rl.Rectangle):
  """Draws "cloudypilot" at the right edge of rect, with a cloud as its first "o"."""
  semi_bold, regular = gui_app.font(FontWeight.SEMI_BOLD), gui_app.font(FontWeight.NORMAL)
  top = rect.y + (rect.height - FONT_SIZE * FONT_SCALE) / 2
  x = rect.x + rect.width

  def draw_left(font: rl.Font, text: str, color: rl.Color):
    nonlocal x
    x -= measure_text_cached(font, text, FONT_SIZE, LETTER_SPACING).x
    rl.draw_text_ex(font, text, rl.Vector2(x, top), FONT_SIZE, LETTER_SPACING, color)

  draw_left(regular, "pilot", ACCENT)
  draw_left(semi_bold, "udy", nord.TEXT)
  cloud_w = CLOUD_WIDTH * CLOUD_SCALE + 2 * CLOUD_MARGIN
  x -= cloud_w
  draw_cloud(rl.Vector2(x + cloud_w / 2, top + BASELINE * FONT_SIZE - CLOUD_HEIGHT / 2), CLOUD_SCALE, ACCENT)
  draw_left(semi_bold, "cl", nord.TEXT)
