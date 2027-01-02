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

ROAD = {"drive": "a", "step": 5.0, "speed": [20.0] * 400, "curvature": [0.01] * 400,
        "steering": {"step": 0.1, "requested": [None] * 300 + [2.0] * 300, "actual": [2.0] * 600}}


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

  @parameterized.expand([(False, False, False), (True, False, True), (False, True, True), (True, True, True)])
  def test_clock_format(self, clock_24h, is_metric, use_24h):
    Params().put("ScreenSaverAnimation", int(ScreenSaverAnimation.CLOUDS), block=True)
    Params().put_bool("ScreenSaverClock", True, block=True)
    Params().put_bool("Clock24Hour", clock_24h, block=True)
    Params().put_bool("IsMetric", is_metric, block=True)
    with patch.object(screen_saver, "WanderingClock") as clock:
      self._screen_saver(300)
    assert clock.call_args.args[1] == use_24h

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

  def _draw_trace(self, position, road=ROAD):
    with patch.object(scenes.subprocess, "Popen"), patch.object(scenes, "load_road", return_value=road), patch.object(scenes, "rl") as rl, \
         patch.object(scenes.nord, "alpha", side_effect=lambda color, _: color), patch.object(scenes, "draw_polygon") as draw:
      rl.get_frame_time.return_value = 0.0
      trace = scenes.SteeringTrace()
      trace._position = position
      trace.render(Mock(x=0, y=0, width=2160, height=1080))
    for call in draw.call_args_list:
      assert np.isfinite(call.args[1]).all()
    lines = [call.args[1] for call in draw.call_args_list if "gradient" in call.kwargs]
    return [(line[:, 0].min(), line[:, 0].max()) for line in lines], len(draw.call_args_list) - len(lines)

  def test_trace_only_shows_a_request_while_steering_is_on(self):
    lines, dots = self._draw_trace(20.0)
    assert (len(lines), dots) == (1, 1)
    (requested, actual), dots = self._draw_trace(40.0)
    assert dots == 2
    self.assertAlmostEqual(requested[1], actual[1], delta=5)
    self.assertAlmostEqual(requested[1] - requested[0], 10 * scenes.SteeringTrace.PX_PER_S, delta=20)

  @parameterized.expand([(0.0,), (0.05,), (0.1,), (59.9,)])
  def test_trace_draws_at_either_end(self, position):
    self._draw_trace(position)
    self._draw_trace(position, road=None)

  def test_code_only_rains_from_clouds(self):
    rain = scenes.CodeRain()
    rain._fill(20, 60)
    solid = np.zeros((20, 60))
    solid[2:6, 10:20] = 1.0
    assert not rain._rain(10.0, np.zeros((20, 60))).any()
    fallen = np.zeros((20, 60))
    for _ in range(400):
      light = rain._rain(0.05, solid)
      assert light.min() >= 0 and light.max() <= 1
      fallen = np.maximum(fallen, light)
    assert not fallen[:6].any()
    assert np.array_equal(np.flatnonzero(fallen[6:].any(axis=0)), np.arange(10, 20))
    assert fallen[6:, 10:20].all()

  def test_code_rain_draws_on_screen(self):
    rect = Mock(x=0, y=0, width=2160, height=1080)
    with patch.object(scenes, "rl") as rl, patch.object(scenes, "_code_font"), patch.object(scenes, "draw_cloud"), \
         patch.object(scenes.time, "monotonic", side_effect=np.arange(0, 100, 0.5)):
      rl.get_frame_time.return_value = 0.5
      rain = scenes.CodeRain()
      for _ in range(40):
        rain.render(rect)
      assert rl._orig_draw_text_ex.call_count > 1000
      positions = [call.args for call in rl.Vector2.call_args_list]
      # The clouds stay in the top half, so only rain gets this low
      assert max(y for _, y in positions) > rect.height * 0.9
      for x, y in positions:
        assert -scenes.CLOUD_WIDTH * 4 < x < rect.width + scenes.CLOUD_WIDTH * 4 and 0 <= y < rect.height
