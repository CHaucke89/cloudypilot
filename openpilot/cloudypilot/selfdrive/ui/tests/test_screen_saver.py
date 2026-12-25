from unittest.mock import patch

import numpy as np

from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.cloudypilot.layouts.settings.display import ANIMATION_NAMES
from openpilot.system.ui.cloudypilot.widgets import screen_saver_scenes as scenes
from openpilot.system.ui.cloudypilot.widgets.screen_saver import ScreenSaverAnimation

ROAD = {"drive": "a", "step": 5.0, "speed": [20.0] * 400, "curvature": [0.01] * 400}


class TestScreenSaver(OpenpilotTestCase):
  def test_every_animation_can_be_picked(self):
    assert set(ANIMATION_NAMES) == set(ScreenSaverAnimation)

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
