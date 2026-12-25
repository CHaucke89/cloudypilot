from unittest.mock import Mock, patch

import numpy as np

from openpilot.cloudypilot.common.screen_saver import ALWAYS_ON, DURATIONS
from openpilot.common.parameterized import parameterized
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.display import ANIMATION_NAMES
from openpilot.selfdrive.ui.sunnypilot.ui_state import DeviceSP
from openpilot.system.ui.cloudypilot.widgets import screen_saver, screen_saver_scenes as scenes
from openpilot.system.ui.cloudypilot.widgets.screen_saver import ScreenSaverAnimation, ScreenSaverCP

ROAD = {"drive": "a", "step": 5.0, "speed": [20.0] * 400, "curvature": [0.01] * 400}


class TestScreenSaver(OpenpilotTestCase):
  def test_every_animation_can_be_picked(self):
    assert set(ANIMATION_NAMES) == set(ScreenSaverAnimation)

  def _screen_saver(self, seconds):
    Params().put("ScreenSaverTimeout", seconds, block=True)
    saver = ScreenSaverCP()
    saver.initialize()
    return saver

  def test_default_duration_can_be_picked(self):
    assert Params().get_default_value("ScreenSaverTimeout") in DURATIONS

  @parameterized.expand([(300, False), (14400, False), (ALWAYS_ON, True)])
  def test_duration(self, seconds, runs_on):
    saver = self._screen_saver(seconds)
    with patch.object(screen_saver.gui_app, "font"), patch.object(screen_saver, "measure_text_cached", return_value=Mock(x=100, y=100)), \
         patch.object(screen_saver.time, "monotonic") as now:
      now.return_value = saver._start_time + seconds - 1
      saver._update_state()
      assert saver.is_active
      now.return_value = saver._start_time + 10 * 24 * 3600
      saver._update_state()
      assert saver.is_active == runs_on

  def test_always_on_still_goes_offroad_like_sleep_does(self):
    device = DeviceSP()
    ui_state = Mock(boot_offroad_mode=1, screensaver_enabled=True, screensaver=self._screen_saver(ALWAYS_ON))
    ui_state.screensaver.hide_event()
    with patch("openpilot.selfdrive.ui.sunnypilot.ui_state.gui_app"):
      for _ in range(3):
        device._set_awake(False, ui_state)
    assert device._blocked_by_screensaver
    ui_state.params.put_bool.assert_called_once_with("OffroadMode", True)

  def test_road_switches_to_a_newly_read_drive(self):
    with patch.object(scenes.subprocess, "Popen") as popen, patch.object(scenes, "load_road", return_value=None) as load, \
         patch.object(scenes.rl, "get_frame_time", return_value=0.05):
      popen.return_value.poll.return_value = None
      road = scenes.RoadReplay()
      assert np.ptp(road._curvature) > 0
      load.return_value = ROAD
      road._update()
      assert road._drive is None
      popen.return_value.poll.return_value = 0
      road._update()
      assert road._drive == "a"
      assert set(road._curvature) == {0.01}

  def test_road_starts_over_at_the_end(self):
    with patch.object(scenes.subprocess, "Popen"), patch.object(scenes, "load_road", return_value=ROAD), \
         patch.object(scenes.rl, "get_frame_time", return_value=0.05):
      road = scenes.RoadReplay()
      road._position = road._distance[-1] - 10
      road._update()
      assert road._position == 0.0
