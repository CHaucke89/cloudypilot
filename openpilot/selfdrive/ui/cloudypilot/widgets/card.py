import raylib_nb as rl
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import FontWeight
from openpilot.system.ui.widgets.button import Button
from openpilot.system.ui.widgets.label import gui_label

DISABLED_FADE = 0.6

CARD_COLOR = nord.SURFACE
DIVIDER_COLOR = nord.DIVIDER
VALUE_COLOR = nord.TEXT_MUTED
CARD_PADDING = 56
HEADER_FONT_SIZE = 48
VALUE_FONT_SIZE = 40
TEXT_SPACING = 8
ROW_SPACING = 24
BUTTON_SPACING = 24
BUTTON_HEIGHT = 96
ROW_BUTTON_WIDTH = 300
BUTTON_FONT_SIZE = 44


class ColorButton(Button):
  COLOR: rl.Color
  TEXT_COLOR = nord.TEXT_INK

  def _update_state(self):
    super()._update_state()
    if not self.enabled:
      self._background_color = nord.mix(self.COLOR, CARD_COLOR, DISABLED_FADE)
    else:
      self._background_color = nord.mix(self.COLOR, nord.NORD0, 0.2) if self.is_pressed else self.COLOR
    self._label.set_text_color(self.TEXT_COLOR)


class YellowButton(ColorButton):
  COLOR = nord.NORD13


class OrangeButton(ColorButton):
  COLOR = nord.NORD12


class RedButton(ColorButton):
  COLOR = nord.NORD11
  TEXT_COLOR = nord.TEXT


def render_row(x: float, y: float, w: float, header: str, value: str, button: Button, button_w: float = ROW_BUTTON_WIDTH) -> float:
  text_w = w - button_w - BUTTON_SPACING
  text_y = y + (BUTTON_HEIGHT - (HEADER_FONT_SIZE + TEXT_SPACING + VALUE_FONT_SIZE)) / 2
  gui_label(rl.Rectangle(x, text_y, text_w, HEADER_FONT_SIZE), header, HEADER_FONT_SIZE, nord.TEXT, FontWeight.MEDIUM)
  text_y += HEADER_FONT_SIZE + TEXT_SPACING
  gui_label(rl.Rectangle(x, text_y, text_w, VALUE_FONT_SIZE), value, VALUE_FONT_SIZE, VALUE_COLOR)
  button.render(rl.Rectangle(x + w - button_w, y, button_w, BUTTON_HEIGHT))
  return y + BUTTON_HEIGHT


def render_divider(x: float, y: float, w: float) -> float:
  y += ROW_SPACING / 2
  rl.draw_line_ex(rl.Vector2(x, y), rl.Vector2(x + w, y), 2, DIVIDER_COLOR)
  return y + ROW_SPACING / 2
