from openpilot.cloudypilot.common.screen_saver import ALWAYS_ON, DURATIONS, duration_label
from openpilot.selfdrive.ui.sunnypilot.layouts.settings.display import DisplayLayout
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.cloudypilot.widgets.screen_saver import SCENES, ScreenSaverAnimation
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.lib.multilang import tr, tr_noop
from openpilot.system.ui.sunnypilot.widgets.list_view import button_item_sp, option_item_sp, toggle_item_sp
from openpilot.system.ui.widgets import DialogResult
from openpilot.system.ui.widgets.option_dialog import MultiOptionDialog

ANIMATION_NAMES = {
  ScreenSaverAnimation.BOUNCE: tr_noop("Bounce"),
  ScreenSaverAnimation.DROP: tr_noop("Drop"),
  ScreenSaverAnimation.BOUNCE_ROTATE: tr_noop("Bounce (Rotating)"),
  ScreenSaverAnimation.CLOUDS: tr_noop("Drifting Clouds"),
  ScreenSaverAnimation.ROAD: tr_noop("Road Replay"),
  ScreenSaverAnimation.STEERING: tr_noop("Steering Trace"),
  ScreenSaverAnimation.CODE_RAIN: tr_noop("Code Rain"),
}


class DisplayLayoutCP(DisplayLayout):
  def __init__(self):
    super().__init__()

  def _initialize_items(self):
    items = super()._initialize_items()

    timeout_position = items.index(self._screensaver_timeout)
    self._screensaver_timeout = items[timeout_position] = option_item_sp(
      param="ScreenSaverTimeout",
      title=lambda: tr("Screen Saver Duration"),
      description=lambda: tr("How long the screen saver runs before the screen turns off. Always On keeps it running until you drive " +
                             "or the device shuts down, which uses more of the car's battery."),
      min_value=0,
      max_value=len(DURATIONS) - 1,
      value_map=dict(enumerate(DURATIONS)),
      label_callback=lambda value: tr("Always On") if value == ALWAYS_ON else duration_label(value),
    )
    self._screensaver_animation = button_item_sp(
      title=lambda: tr("Screen Saver Animation"),
      button_text=lambda: tr("CHANGE"),
      description=lambda: tr("Bounce and Drop move the cloudypilot name around the screen. The others fill it. " +
                             "Road Replay follows the bends of your last drive. Steering Trace draws its steering: the thin line is what was " +
                             "asked for and the thick one is what the car did. Code Rain is clouds raining code."),
      callback=self._select_animation,
    )
    self._screensaver_clock = toggle_item_sp(
      param="ScreenSaverClock",
      title=lambda: tr("Screen Saver Clock"),
      description=lambda: tr("Show the time and date on every screen saver that fills the screen. " +
                             "They move to a new spot every minute."),
    )

    items[timeout_position + 1:timeout_position + 1] = [self._screensaver_animation, self._screensaver_clock]
    return items

  @staticmethod
  def _current_animation() -> int:
    return int(ui_state.params.get("ScreenSaverAnimation", return_default=True))

  def _select_animation(self):
    names = {tr(name): animation for animation, name in ANIMATION_NAMES.items()}

    def on_result(result: DialogResult):
      if result == DialogResult.CONFIRM:
        ui_state.params.put("ScreenSaverAnimation", int(names[dialog.selection]))

    current = next((name for name, animation in names.items() if animation == self._current_animation()), "")
    dialog = MultiOptionDialog(tr("Screen Saver Animation"), list(names), current, callback=on_result)
    gui_app.push_widget(dialog)

  def _update_state(self):
    super()._update_state()

    enabled = self._screensaver_toggle.action_item.get_state()
    animation = self._current_animation()
    self._screensaver_animation.set_visible(enabled)
    self._screensaver_animation.action_item.set_value(tr(ANIMATION_NAMES.get(animation, "")))
    self._screensaver_clock.set_visible(enabled and animation in SCENES)
