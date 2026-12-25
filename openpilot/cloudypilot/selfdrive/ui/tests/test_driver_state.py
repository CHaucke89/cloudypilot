from unittest import mock

import raylib_nb as rl

from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.onroad.driver_state import FADED_OPACITY, DriverStateRendererCP
from openpilot.selfdrive.ui.onroad.augmented_road_view import AugmentedRoadView
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.application import MouseEvent, MousePos, gui_app

ON_ICON = MousePos(150, 900)
OFF_ICON = MousePos(1000, 500)


class TestDriverIconFade(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    ui_state.params.remove("DriverIconFaded")
    with mock.patch.object(gui_app, "texture"):
      self.icon = DriverStateRendererCP()
    self.icon.set_rect(rl.Rectangle(0, 0, 2160, 1080))
    self.icon.position_x, self.icon.position_y = 126, 924

  def _tap(self, pos):
    events = [MouseEvent(pos, 0, True, False, True, 0.0), MouseEvent(pos, 0, False, True, False, 0.1)]
    with mock.patch.object(gui_app, "_mouse_events", events):
      self.icon._process_mouse_events()

  def _settle(self):
    for _ in range(200):
      self.icon._update_opacity()
    return self.icon.opacity_scale

  def test_tap_fades_and_second_tap_restores(self):
    assert self._settle() == 1.0
    self._tap(ON_ICON)
    self.assertAlmostEqual(self._settle(), FADED_OPACITY, places=3)
    self._tap(ON_ICON)
    self.assertAlmostEqual(self._settle(), 1.0, places=3)

  def test_tap_elsewhere_does_nothing(self):
    self._tap(OFF_ICON)
    assert self._settle() == 1.0

  def test_choice_is_kept_after_restart(self):
    ui_state.params.put_bool("DriverIconFaded", True, block=True)
    with mock.patch.object(gui_app, "texture"):
      assert DriverStateRendererCP().opacity_scale == FADED_OPACITY

  def test_icon_tap_does_not_toggle_sidebar(self):
    view = mock.Mock(driver_state_renderer=self.icon)
    self.icon.set_visible(True)
    AugmentedRoadView._handle_mouse_press(view, ON_ICON)
    view._click_callback.assert_not_called()
    AugmentedRoadView._handle_mouse_press(view, OFF_ICON)
    view._click_callback.assert_called_once()

  def test_hidden_icon_leaves_the_tap_to_the_sidebar(self):
    view = mock.Mock(driver_state_renderer=self.icon)
    self.icon.set_visible(False)
    AugmentedRoadView._handle_mouse_press(view, ON_ICON)
    view._click_callback.assert_called_once()
