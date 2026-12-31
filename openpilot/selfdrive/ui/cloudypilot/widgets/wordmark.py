from functools import cache
from importlib.resources import as_file

import raylib_nb as rl
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.cloudypilot.lib.cloud import OUTLINE, draw_cloud
from openpilot.system.ui.lib.application import gui_app, FontWeight, FONT_DIR, FONT_SCALE

FONT_SIZE = 60 * FONT_SCALE
LETTER_SPACING = -1
LIGHT_GLYPHS = "pılot"

# Fractions of FONT_SIZE, from Inter's metrics
BASELINE = 0.8
X_HEIGHT = 0.451

CLOUD_SCALE = 0.117
CLOUD_BOTTOM = float(OUTLINE[:, 1].max()) * CLOUD_SCALE
# The cloud is wider than the dot it replaces, so it needs room beside the "l"
CLOUD_SPACING = 2
CLOUD_SHIFT = -1
CLOUD_GAP = 4


@cache
def _light_font() -> rl.Font:
  codepoints = sorted(map(ord, LIGHT_GLYPHS))
  with as_file(FONT_DIR) as fspath:
    font = rl.load_font_ex((fspath / "Inter-Light.ttf").as_posix(), 200, codepoints, len(codepoints))
  rl.set_texture_filter(font.texture, rl.TextureFilter.TEXTURE_FILTER_BILINEAR)
  return font


def draw_wordmark(rect: rl.Rectangle):
  """Draws "cloudypilot" at the right edge of rect, with a cloud dotting the "i"."""
  semi_bold, light = gui_app.font(FontWeight.SEMI_BOLD), _light_font()
  # The patched draw_text_ex swaps in Noto for some languages, and Noto has no dotless i
  draw_text = getattr(rl, "_orig_draw_text_ex", rl.draw_text_ex)
  top = rect.y + (rect.height - FONT_SIZE) / 2
  x = rect.x + rect.width

  def draw_left(font: rl.Font, text: str, color: rl.Color) -> float:
    nonlocal x
    width = rl.measure_text_ex(font, text, FONT_SIZE, LETTER_SPACING).x  # noqa: TID251
    x -= width
    draw_text(font, text, rl.Vector2(x, top), FONT_SIZE, LETTER_SPACING, color)
    x -= LETTER_SPACING
    return width

  draw_left(light, "lot", nord.theme.wordmark)
  x -= CLOUD_SPACING
  stem_w = draw_left(light, "ı", nord.theme.wordmark)
  cloud_x = x + LETTER_SPACING + stem_w / 2 + CLOUD_SHIFT
  cloud_y = top + (BASELINE - X_HEIGHT) * FONT_SIZE - CLOUD_GAP - CLOUD_BOTTOM
  draw_cloud(rl.Vector2(cloud_x, cloud_y), CLOUD_SCALE, nord.theme.wordmark)
  x -= CLOUD_SPACING
  draw_left(light, "p", nord.theme.wordmark)
  draw_left(semi_bold, "cloudy", nord.TEXT)
