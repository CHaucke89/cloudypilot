import time

import raylib_nb as rl
from openpilot.cloudypilot.system.bluetooth import controllers as ctl
from openpilot.cloudypilot.system.bluetooth.controller_input import ControllerInput, button_name
from openpilot.selfdrive.ui.cloudypilot.widgets.card import confirm, draw_rounded, fit_label
from openpilot.selfdrive.ui.ui_state import device, ui_state
from openpilot.system.ui.cloudypilot.lib import nord
from openpilot.system.ui.lib.application import FontWeight, TextAlignment, TextAlignmentVertical, gui_app
from openpilot.system.ui.lib.multilang import tr, tr_noop
from openpilot.system.ui.lib.wrap_text import wrap_text
from openpilot.system.ui.sunnypilot.widgets.list_view import button_item_sp
from openpilot.system.ui.widgets import Widget
from openpilot.system.ui.widgets.button import Button, ButtonStyle, IconButton
from openpilot.system.ui.widgets.label import gui_label
from openpilot.system.ui.widgets.scroller_tici import Scroller

POLL_INTERVAL = 0.25  # seconds
RESEND_AFTER = 3.0
KEEPALIVE = 30.0
START_TIMEOUT = 45.0  # one failed firmware load and its AGNOS retry take about 25 s
INTERACTIVE_TIMEOUT = 120

MARGIN = 70
HEADER_HEIGHT = 100
LIST_WIDTH = 960
COLUMN_GAP = 60
STATUS_HEIGHT = 130
STATUS_FONT_SIZE = 42
PAIR_BUTTON_HEIGHT = 130
NAME_LENGTH = 24

STICK_RADIUS = 130
KNOB_RADIUS = 38
TRIGGER_HEIGHT = 46

ERRORS = {
  "failed": tr_noop("Pairing failed. Hold the controller's pair button until its light flashes fast, then try again."),
  "not_found": tr_noop("That controller is no longer in range. Scan again."),
  "limit": tr_noop("4 controllers are already saved. Forget one first."),
}


def _short(name: str) -> str:
  return name if len(name) <= NAME_LENGTH else name[:NAME_LENGTH - 3].rstrip() + "..."


class ControllersLayout(Widget):
  """Pairs game controllers and shows their live input. The session, and every controller link, ends with this screen."""

  def __init__(self):
    super().__init__()
    self._params = ui_state.params
    self._input = ControllerInput()
    self._state: dict = {}
    self._request: tuple[str, str | None] = ("open", None)
    self._seq = 0
    self._sent_at = 0.0
    self._opened_at = 0.0
    self._last_poll = float("-inf")
    self._rows: tuple | None = None

    self._close_btn = self._child(IconButton(gui_app.texture("icons/close2.png", 80, 80)))
    self._close_btn.set_click_callback(self._close_screen)
    self._pair_btn = self._child(Button(self._pair_text, lambda: self._send("scan"), font_size=50, button_style=ButtonStyle.PRIMARY, border_radius=28))
    self._pair_btn.set_enabled(lambda: self.enabled and self._idle and not self._state.get("scanning"))
    self._scroller = self._child(Scroller([], line_separator=True, spacing=0))

  # *** session ***

  def show_event(self):
    super().show_event()
    device.set_override_interactive_timeout(INTERACTIVE_TIMEOUT)
    # a tick, not _update_state: the session has to stay alive while a confirm dialog is on top
    gui_app.add_nav_stack_tick(self._tick)
    self._state = {}
    self._opened_at = time.monotonic()
    self._send("open")

  def hide_event(self):
    super().hide_event()
    gui_app.remove_nav_stack_tick(self._tick)
    device.set_override_interactive_timeout(None)
    self._input.close()
    self._send("close")

  @property
  def _acked(self) -> bool:
    return self._state.get("seq") == self._seq

  @property
  def _idle(self) -> bool:
    return self._acked and bool(self._state.get("ready")) and not self._state.get("pairing")

  def _send(self, action: str, address: str | None = None):
    self._request = (action, address)
    self._sent_at = time.monotonic()
    self._seq = ctl.write_request(self._params, action, address)

  def _tick(self):
    if not ui_state.is_offroad():
      gui_app.pop_widgets_to(self, instant=True)
      self._close_screen()
      return

    if self._input.update():
      device.set_override_interactive_timeout(INTERACTIVE_TIMEOUT)

    now = time.monotonic()
    if now - self._last_poll < POLL_INTERVAL:
      return
    self._last_poll = now
    self._state = ctl.read_state(self._params)
    if not self._acked:
      if now - self._sent_at > RESEND_AFTER:
        # the daemon drops a request that lands while it removes the one before
        self._sent_at = now
        ctl.write_request(self._params, *self._request, seq=self._seq)
    elif now - self._sent_at > KEEPALIVE:
      self._send("open")
    self._sync_rows()

  def _close_screen(self):
    if gui_app.get_active_widget() is self:
      gui_app.pop_widget()

  # *** controller list ***

  def _pair_text(self) -> str:
    return tr("Scanning...") if self._state.get("scanning") else tr("Pair new controller")

  def _sync_rows(self):
    saved = ctl.load(self._params)
    found = self._state.get("found", [])
    connected = self._state.get("connected", [])
    rows = (saved, found, connected)
    if rows == self._rows:
      return
    self._rows = rows
    items = []
    for controller in saved:
      item = button_item_sp(_short(controller["name"]), lambda: tr("FORGET"), callback=lambda c=controller: self._forget(c),
                            enabled=lambda: self._idle)
      if controller["address"] in connected:
        item.title_color = nord.NORD14
      items.append(item)
    for controller in found:
      items.append(button_item_sp(_short(controller["name"]), lambda: tr("PAIR"), callback=lambda c=controller: self._send("pair", c["address"]),
                                  enabled=lambda: self._idle))
    self._scroller._items.clear()
    for item in items:
      self._scroller.add_widget(item)

  def _forget(self, controller: dict):
    confirm(tr("Forget \"{}\"?").format(controller["name"]), tr("Forget"), lambda: self._send("forget", controller["address"]), danger=True)

  def _status(self) -> tuple[str, rl.Color]:
    state = self._state
    if state.get("error") in ERRORS:
      return tr(ERRORS[state["error"]]), nord.NORD13
    if state.get("pairing"):
      return tr("Pairing {}. Phones reconnect afterwards.").format(state["pairing"]), nord.TEXT
    if not state.get("ready"):
      if time.monotonic() - self._opened_at > START_TIMEOUT:
        return tr("Bluetooth did not start. Close this screen and try again."), nord.NORD13
      return tr("Starting Bluetooth..."), nord.TEXT_MUTED
    if state.get("scanning"):
      return tr("Hold the controller's pair button until its light flashes fast."), nord.TEXT
    return tr("Bluetooth LE only. Controllers connect while this screen is open or Joystick Debug Mode is on."), nord.TEXT_MUTED

  # *** drawing ***

  def _render(self, rect: rl.Rectangle):
    rl.draw_rectangle_rec(rect, nord.BACKGROUND)
    x, y = rect.x + MARGIN, rect.y + MARGIN
    width, height = rect.width - 2 * MARGIN, rect.height - 2 * MARGIN

    self._close_btn.render(rl.Rectangle(x - 20, y - 10, 120, 120))
    gui_label(rl.Rectangle(x + 130, y, width - 130, HEADER_HEIGHT), tr("Controllers"), 75, nord.TEXT, FontWeight.SEMI_BOLD)
    y += HEADER_HEIGHT + 40
    height -= HEADER_HEIGHT + 40

    text, color = self._status()
    lines = wrap_text(gui_app.font(FontWeight.NORMAL), text, STATUS_FONT_SIZE, LIST_WIDTH)
    for i, line in enumerate(lines[:3]):
      gui_label(rl.Rectangle(x, y + i * STATUS_FONT_SIZE * 1.1, LIST_WIDTH, STATUS_FONT_SIZE), line, STATUS_FONT_SIZE, color)
    list_y = y + STATUS_HEIGHT + 20
    list_height = height - STATUS_HEIGHT - PAIR_BUTTON_HEIGHT - 50
    self._scroller.render(rl.Rectangle(x, list_y, LIST_WIDTH, list_height))
    self._pair_btn.render(rl.Rectangle(x, y + height - PAIR_BUTTON_HEIGHT, LIST_WIDTH, PAIR_BUTTON_HEIGHT))

    self._draw_input(rl.Rectangle(x + LIST_WIDTH + COLUMN_GAP, y, width - LIST_WIDTH - COLUMN_GAP, height))

  def _draw_input(self, rect: rl.Rectangle):
    draw_rounded(rect, 44, nord.SURFACE)
    if not self._input.connected:
      message = tr("Turn the controller on to test it") if ctl.load(self._params) else tr("Pair a controller to test it")
      fit_label(rl.Rectangle(rect.x + 40, rect.y, rect.width - 80, rect.height), message, 50, nord.TEXT_MUTED, alignment=TextAlignment.CENTER)
      return

    pad = 60
    trigger_width = (rect.width - 3 * pad) / 2
    self._draw_trigger(rl.Rectangle(rect.x + pad, rect.y + pad, trigger_width, TRIGGER_HEIGHT), "LT", self._input.axis("left_trigger"))
    self._draw_trigger(rl.Rectangle(rect.x + 2 * pad + trigger_width, rect.y + pad, trigger_width, TRIGGER_HEIGHT), "RT",
                       self._input.axis("right_trigger"))

    stick_y = rect.y + pad + TRIGGER_HEIGHT + 110 + STICK_RADIUS
    for center_x, label, role in ((rect.x + rect.width * 0.27, tr("Left stick"), "left"), (rect.x + rect.width * 0.73, tr("Right stick"), "right")):
      self._draw_stick(rl.Vector2(center_x, stick_y), label, self._input.axis(f"{role}_x"), self._input.axis(f"{role}_y"))

    pressed = sorted({button_name(code) for code in self._input.buttons}) + self._dpad()
    text = "  ".join(pressed) if pressed else tr("Press any button")
    label_y = stick_y + STICK_RADIUS + 100
    fit_label(rl.Rectangle(rect.x + pad, label_y, rect.width - 2 * pad, rect.y + rect.height - label_y - 20), text, 60,
              nord.NORD14 if pressed else nord.TEXT_MUTED, FontWeight.SEMI_BOLD, TextAlignment.CENTER)

  def _dpad(self) -> list[str]:
    x, y = self._input.axis("dpad_x"), self._input.axis("dpad_y")
    directions = ((x < -0.5, tr("Left")), (x > 0.5, tr("Right")), (y < -0.5, tr("Up")), (y > 0.5, tr("Down")))
    return [name for active, name in directions if active]

  def _draw_trigger(self, rect: rl.Rectangle, label: str, value: float):
    draw_rounded(rect, TRIGGER_HEIGHT / 2, nord.CONTROL)
    if value > 0.01:
      draw_rounded(rl.Rectangle(rect.x, rect.y, max(TRIGGER_HEIGHT, rect.width * value), rect.height), TRIGGER_HEIGHT / 2, nord.theme.controller_trigger)
    gui_label(rl.Rectangle(rect.x, rect.y + rect.height + 8, rect.width, 44), f"{label}  {value:.2f}", 38, nord.TEXT_MUTED,
              alignment=TextAlignment.CENTER, alignment_vertical=TextAlignmentVertical.TOP)

  def _draw_stick(self, center: rl.Vector2, label: str, x: float, y: float):
    rl.draw_circle_v(center, STICK_RADIUS, nord.CONTROL)
    travel = STICK_RADIUS - KNOB_RADIUS
    rl.draw_circle_v(rl.Vector2(center.x + x * travel, center.y + y * travel), KNOB_RADIUS, nord.theme.controller_stick)
    text_y = center.y + STICK_RADIUS + 12
    gui_label(rl.Rectangle(center.x - 228, text_y, 456, 44), f"{label}  {x:+.2f}  {y:+.2f}", 34, nord.TEXT_MUTED,
              alignment=TextAlignment.CENTER, alignment_vertical=TextAlignmentVertical.TOP)
