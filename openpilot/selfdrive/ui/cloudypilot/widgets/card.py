from collections.abc import Callable

import raylib_nb as rl
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app, FontWeight
from openpilot.system.ui.widgets import DialogResult
from openpilot.system.ui.widgets.button import Button, ButtonStyle
from openpilot.system.ui.widgets.confirm_dialog import ConfirmDialog
from openpilot.system.ui.widgets.label import gui_label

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


def confirm(prompt: str, confirm_text: str, on_confirm: Callable[[], None], danger: bool = False):
  def on_result(result: DialogResult):
    if result == DialogResult.CONFIRM:
      on_confirm()

  gui_app.push_widget(ConfirmDialog(prompt, confirm_text, callback=on_result,
                                    confirm_style=ButtonStyle.DANGER if danger else ButtonStyle.PRIMARY))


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
