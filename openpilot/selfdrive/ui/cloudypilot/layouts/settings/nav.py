from collections.abc import Callable

import raylib_nb as rl
from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.selfdrive.ui.cloudypilot.widgets.card import draw_rounded, fit_label
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import gui_app, FontWeight
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.widgets import Widget
from openpilot.system.ui.widgets.label import gui_label
from openpilot.system.ui.widgets.scroller_tici import Scroller

TAB_HEIGHT = 108
TAB_FONT_SIZE = 52
TAB_MARGIN = 30
TAB_RADIUS = 32
BADGE_SIZE = 76
BADGE_RADIUS = 22
BADGE_MARGIN = (TAB_HEIGHT - BADGE_SIZE) // 2
ICON_SIZE = 46
TEXT_SPACING = 24
HEADING_HEIGHT = 84
HEADING_FONT_SIZE = 34
FADE_HEIGHT = 90
SLIDE_RC = 0.06


class Heading(Widget):
  def __init__(self, text: str, color: rl.Color, width: float):
    super().__init__()
    self._text = text
    self._color = color
    self.set_rect(rl.Rectangle(0, 0, width, HEADING_HEIGHT))

  def _render(self, rect: rl.Rectangle):
    text_rect = rl.Rectangle(rect.x + TAB_MARGIN + BADGE_MARGIN, rect.y + 20, rect.width, rect.height - 20)
    gui_label(text_rect, tr(self._text), HEADING_FONT_SIZE, self._color, FontWeight.SEMI_BOLD)


class Tab(Widget):
  def __init__(self, text: str, icon: str, color: rl.Color, width: float, selected: Callable[[], bool], on_click: Callable[[], None]):
    super().__init__()
    self._text = text
    self._icon = gui_app.texture(icon, ICON_SIZE, ICON_SIZE, keep_aspect_ratio=True)
    self._color = color
    self._selected = selected
    self.set_rect(rl.Rectangle(0, 0, width, TAB_HEIGHT))
    self.set_click_callback(on_click)

  def _render(self, rect: rl.Rectangle):
    selected = self._selected()
    badge = rl.Rectangle(rect.x + TAB_MARGIN + BADGE_MARGIN, rect.y + BADGE_MARGIN, BADGE_SIZE, BADGE_SIZE)
    draw_rounded(badge, BADGE_RADIUS, self._color if selected else nord.SURFACE)
    icon_pos = rl.Vector2(badge.x + (BADGE_SIZE - self._icon.width) / 2, badge.y + (BADGE_SIZE - self._icon.height) / 2)
    rl.draw_texture_ex(self._icon, icon_pos, 0.0, 1.0, nord.TEXT_INK if selected else self._color)

    text_x = badge.x + BADGE_SIZE + TEXT_SPACING
    text_rect = rl.Rectangle(text_x, rect.y, rect.x + rect.width - TAB_MARGIN - text_x, rect.height)
    fit_label(text_rect, tr(self._text), TAB_FONT_SIZE, nord.TEXT if selected or self.is_pressed else nord.TEXT_MUTED, FontWeight.MEDIUM)


class Highlight(Widget):
  """The rounded bar behind the selected tab. It has no height, so as the first item it draws under the others."""
  def __init__(self, width: float):
    super().__init__()
    self.set_rect(rl.Rectangle(0, 0, width, 0))
    self._y = FirstOrderFilter(0, SLIDE_RC, 1 / gui_app.target_fps)

  def move_to(self, y: float, animate: bool = True):
    if animate:
      self._y.update(y)
    else:
      self._y.x = y

  def _render(self, rect: rl.Rectangle):
    draw_rounded(rl.Rectangle(rect.x + TAB_MARGIN, rect.y + self._y.x, rect.width - TAB_MARGIN, TAB_HEIGHT), TAB_RADIUS, nord.CONTROL)


class TabList(Widget):
  """Tabs under section headings, with a highlight that slides to the selected one."""
  def __init__(self, width: float, selected: Callable[[], int]):
    super().__init__()
    self._width = width
    self._selected = selected
    self._highlight = Highlight(width)
    self._scroller = Scroller([self._highlight], spacing=0)
    self._tab_y: dict[int, float] = {}
    self._content_height = 0.0

  def add_section(self, title: str, color: rl.Color):
    self._add(Heading(title, color, self._width))

  def add_tab(self, key: int, name: str, icon: str, color: rl.Color, on_click: Callable[[], None]):
    self._tab_y[key] = self._content_height
    self._add(Tab(name, icon, color, self._width, lambda: self._selected() == key, on_click))

  def _add(self, item: Widget):
    self._scroller.add_widget(item)
    self._content_height += item.rect.height

  def show_selected(self, view_height: float):
    """Jump to the selected tab, which can start out of view when a shortcut opened its panel."""
    y = self._tab_y[self._selected()]
    self._highlight.move_to(y, animate=False)
    offset = 0.0
    if y + TAB_HEIGHT > view_height - FADE_HEIGHT:
      offset = min(y - (view_height - TAB_HEIGHT) / 2, self._content_height - view_height)
    self._scroller.scroll_panel.set_offset(-offset)

  def _render(self, rect: rl.Rectangle):
    self._highlight.move_to(self._tab_y[self._selected()])
    self._scroller.render(rect)

    # Fade whichever edge has more tabs past it
    clear = nord.alpha(nord.BACKGROUND, 0)
    above = -self._scroller.scroll_panel.offset
    below = self._content_height - rect.height - above
    x, width = int(rect.x), int(rect.width)
    if above > 1:
      rl.draw_rectangle_gradient_v(x, int(rect.y), width, FADE_HEIGHT, nord.BACKGROUND, clear)
    if below > 1:
      rl.draw_rectangle_gradient_v(x, int(rect.y + rect.height) - FADE_HEIGHT, width, FADE_HEIGHT, clear, nord.BACKGROUND)
