from collections.abc import Callable
from statistics import NormalDist

import raylib_nb as rl
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app, FontWeight, FONT_SCALE, TextAlignment
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.lib.text_measure import measure_text_cached
from openpilot.system.ui.lib.wrap_text import wrap_text
from openpilot.system.ui.widgets import DialogResult, Widget
from openpilot.system.ui.widgets.button import Button, ButtonStyle
from openpilot.system.ui.widgets.confirm_dialog import ConfirmDialog
from openpilot.system.ui.widgets.label import gui_label

CARD_RADIUS = 44
CORNER_SEGMENTS = 20
CARD_COLOR = nord.SURFACE
CARD_PRESSED = nord.CONTROL_DISABLED
CARD_PADDING = 52
CAPTION_FONT_SIZE = 38
HEADLINE_FONT_SIZE = 68
CHEVRON_SIZE = 44

# shadow-card in the design system: 0 1px 2px rgba(0, 0, 0, 0.2)
SHADOW_OFFSET = 1
SHADOW_BLUR = 2
SHADOW_ALPHA = 0.2

SHEET_MARGIN = 200
SHEET_PADDING = 60
SHEET_BUTTON_HEIGHT = 140
SHEET_BUTTON_RADIUS = 28
SHEET_SPACING = 30
SHEET_TITLE_FONT_SIZE = 70
SHEET_SUBTITLE_FONT_SIZE = 45


def _roundness(rect: rl.Rectangle, radius: float) -> float:
  # raylib takes roundness as a fraction of the shorter side, so equal values give unequal corners
  return min(1.0, 2 * radius / min(rect.width, rect.height))


def draw_rounded(rect: rl.Rectangle, radius: float, color: rl.Color):
  rl.draw_rectangle_rounded(rect, _roundness(rect, radius), CORNER_SEGMENTS, color)


def _shadow_rings(offset: int, blur: int, alpha: float) -> list[tuple[int, rl.Color]]:
  """The 1px rings that make up a shadow: how far out each one starts, and its color."""
  # CSS blur is a Gaussian with a standard deviation of half the blur radius
  gaussian = NormalDist(sigma=blur / 2)
  # Only the rings that can show past the shape: it covers everything further in
  return [(start, rl.Color(0, 0, 0, round(255 * alpha * gaussian.cdf(-start - 0.5)))) for start in range(-offset, blur)]


SHADOW_RINGS = _shadow_rings(SHADOW_OFFSET, SHADOW_BLUR, SHADOW_ALPHA)


def draw_shadow(rect: rl.Rectangle, radius: float):
  for start, color in SHADOW_RINGS:
    inner = rl.Rectangle(rect.x - start, rect.y - start + SHADOW_OFFSET, rect.width + 2 * start, rect.height + 2 * start)
    rl.draw_rectangle_rounded_lines_ex(inner, _roundness(inner, radius + start), CORNER_SEGMENTS, 1, color)


def draw_raised(rect: rl.Rectangle, radius: float, color: rl.Color):
  draw_shadow(rect, radius)
  draw_rounded(rect, radius, color)


def fit_label(rect: rl.Rectangle, text: str, font_size: int, color: rl.Color, font_weight: FontWeight = FontWeight.NORMAL,
              alignment: int = TextAlignment.LEFT):
  """Draw one line, shrunk to fit the width."""
  width = measure_text_cached(gui_app.font(font_weight), text, font_size).x
  size = font_size if width <= rect.width else int(font_size * rect.width / width)
  gui_label(rect, text, size, color, font_weight, alignment)


def confirm(prompt: str, confirm_text: str, on_confirm: Callable[[], None], danger: bool = False):
  def on_result(result: DialogResult):
    if result == DialogResult.CONFIRM:
      on_confirm()

  gui_app.push_widget(ConfirmDialog(prompt, confirm_text, callback=on_result,
                                    confirm_style=ButtonStyle.DANGER if danger else ButtonStyle.PRIMARY))


class Card(Widget):
  """A tappable card: small title, large headline and a footer."""
  def __init__(self, title: Callable[[], str], color: rl.Color):
    super().__init__()
    self._title = title
    self._color = color
    self._chevron = gui_app.texture("icons/chevron_right.png", CHEVRON_SIZE, CHEVRON_SIZE)

  def _headline(self) -> str:
    raise NotImplementedError

  def _footer(self) -> str:
    raise NotImplementedError

  def _render(self, rect: rl.Rectangle):
    draw_raised(rect, CARD_RADIUS, CARD_PRESSED if self.is_pressed else CARD_COLOR)

    x = rect.x + CARD_PADDING
    w = rect.width - 2 * CARD_PADDING
    caption_h = CAPTION_FONT_SIZE * FONT_SCALE
    title_y = rect.y + CARD_PADDING - 6
    footer_y = rect.y + rect.height - CARD_PADDING + 6 - caption_h

    title_weight = FontWeight.MEDIUM if nord.current_theme().medium_card_titles else FontWeight.NORMAL
    gui_label(rl.Rectangle(x, title_y, w - CHEVRON_SIZE, caption_h), self._title(), CAPTION_FONT_SIZE, self._color, title_weight)
    rl.draw_texture_ex(self._chevron, rl.Vector2(x + w - CHEVRON_SIZE + 10, title_y), 0.0, 1.0, self._color)
    gui_label(rl.Rectangle(x, footer_y, w, caption_h), self._footer(), CAPTION_FONT_SIZE, nord.TEXT_MUTED)

    line_h = HEADLINE_FONT_SIZE * FONT_SCALE
    y = title_y + caption_h + 8
    max_lines = max(1, int((footer_y - y) // line_h))
    lines = wrap_text(gui_app.font(FontWeight.SEMI_BOLD), self._headline(), HEADLINE_FONT_SIZE, int(w))
    # What doesn't fit goes on the last line, where gui_label cuts it off with an ellipsis
    lines = lines[:max_lines - 1] + [" ".join(lines[max_lines - 1:])]
    for line in lines:
      gui_label(rl.Rectangle(x, y, w, line_h), line, HEADLINE_FONT_SIZE, nord.TEXT, FontWeight.SEMI_BOLD)
      y += line_h


def sheet_button(text: Callable[[], str], on_click: Callable[[], None]) -> Button:
  return Button(text, on_click, border_radius=SHEET_BUTTON_RADIUS)


class ActionSheet(Widget):
  """A panel of rows of buttons, with a close button under them."""
  def __init__(self, title: Callable[[], str], rows: list[list[Button]], subtitle: Callable[[], str] = lambda: ""):
    super().__init__()
    self._title = title
    self._subtitle = subtitle
    self._rows = [*rows, [sheet_button(lambda: tr("Close"), gui_app.pop_widget)]]

  def _update_state(self):
    # An open sheet would otherwise cover the driving view
    if ui_state.started and gui_app.widget_in_stack(self):
      gui_app.pop_widget()

  def _render(self, rect: rl.Rectangle):
    subtitle_lines = self._subtitle().splitlines()
    title_h = SHEET_TITLE_FONT_SIZE * FONT_SCALE
    subtitle_h = SHEET_SUBTITLE_FONT_SIZE * FONT_SCALE
    height = 2 * SHEET_PADDING + title_h + len(subtitle_lines) * subtitle_h + len(self._rows) * (SHEET_SPACING + SHEET_BUTTON_HEIGHT)
    panel = rl.Rectangle(rect.x + SHEET_MARGIN, rect.y + (rect.height - height) / 2, rect.width - 2 * SHEET_MARGIN, height)
    draw_rounded(panel, CARD_RADIUS, CARD_COLOR)

    x = panel.x + SHEET_PADDING
    y = panel.y + SHEET_PADDING
    w = panel.width - 2 * SHEET_PADDING
    gui_label(rl.Rectangle(x, y, w, title_h), self._title(), SHEET_TITLE_FONT_SIZE, nord.TEXT, FontWeight.BOLD)
    y += title_h
    for line in subtitle_lines:
      fit_label(rl.Rectangle(x, y, w, subtitle_h), line, SHEET_SUBTITLE_FONT_SIZE, nord.TEXT_MUTED)
      y += subtitle_h

    for row in self._rows:
      y += SHEET_SPACING
      button_w = (w - SHEET_SPACING * (len(row) - 1)) / len(row)
      for i, button in enumerate(row):
        button.render(rl.Rectangle(x + i * (button_w + SHEET_SPACING), y, button_w, SHEET_BUTTON_HEIGHT))
      y += SHEET_BUTTON_HEIGHT
