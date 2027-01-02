from openpilot.common.test import OpenpilotTestCase
from openpilot.cloudypilot.tools.explainers.blinker import (DELAY_RANGE_S, MERGE_GAP_S, BlinkerSettings, blinker_episodes, build_clip,
                                                            find_candidates, simulate_pause)
from openpilot.cloudypilot.tools.explainers.channels import read_channels
from openpilot.cloudypilot.tools.explainers.tests.fake_log import LANE_CHANGE, SLOW_TURN, drive, init_data

CLIP_KEYS = {"version", "explainer", "hz", "commit", "recorded", "t", "vEgo", "steeringAngleDeg", "leftBlinker", "rightBlinker", "steeringPressed",
             "enabled", "latActive"}
SETTINGS = BlinkerSettings(enabled=True, min_speed=20, reengage_delay=2, is_metric=False)


class TestBlinkerSettings(OpenpilotTestCase):
  def test_defaults_match_params_keys(self):
    self.assertEqual(BlinkerSettings.from_params({}), BlinkerSettings(enabled=False, min_speed=20, reengage_delay=0, is_metric=False))

  def test_parses_params(self):
    s = BlinkerSettings.from_params({"BlinkerPauseLateralControl": "1", "BlinkerMinLateralControlSpeed": "30", "BlinkerLateralReengageDelay": "3",
                                     "IsMetric": "1", "BlinkerMinLateralControlSpeedBad": "x"})
    self.assertEqual(s, BlinkerSettings(enabled=True, min_speed=30, reengage_delay=3, is_metric=True))
    self.assertAlmostEqual(s.min_speed_ms, 30 / 3.6)

  def test_bad_value_falls_back(self):
    self.assertEqual(BlinkerSettings.from_params({"BlinkerMinLateralControlSpeed": "fast"}).min_speed, 20)


class TestEpisodes(OpenpilotTestCase):
  def test_merges_short_gaps_and_splits_long_ones(self):
    on = {"leftBlinker": True, "rightBlinker": False}
    off = {"leftBlinker": False, "rightBlinker": False}
    samples = [(0., on), (1., on), (1. + MERGE_GAP_S * 0.9, on), (5., off), (10., on)]
    self.assertEqual(blinker_episodes(samples), [(0., 1. + MERGE_GAP_S * 0.9), (10., 10.)])

  def test_hazards_are_not_a_turn(self):
    self.assertEqual(blinker_episodes([(0., {"leftBlinker": True, "rightBlinker": True})]), [])


class TestFindCandidates(OpenpilotTestCase):
  def test_slow_turn_outranks_lane_change(self):
    ch = read_channels(drive(LANE_CHANGE + SLOW_TURN))
    turn, lane_change = find_candidates(ch, SETTINGS)
    self.assertTrue(turn.paused and turn.engaged_before)
    self.assertGreater(turn.max_angle_deg, 100.)
    self.assertFalse(lane_change.paused)
    self.assertIsNone(lane_change.reengaged_after)
    self.assertAlmostEqual(turn.start, 33., delta=0.02)
    reengaged_after = turn.reengaged_after
    assert reengaged_after is not None
    self.assertAlmostEqual(reengaged_after, 1.5, delta=0.02)

  def test_clip_window_stays_inside_log(self):
    for phases, start in ((SLOW_TURN, 2.), (SLOW_TURN[1:], 0.)):
      turn = find_candidates(read_channels(drive(phases)), SETTINGS)[0]
      self.assertEqual(turn.clip_window()[0], start)


class TestSimulatePause(OpenpilotTestCase):
  def test_delay_holds_pause_after_blinker_off(self):
    dt = 0.05
    left = [1] * 20 + [0] * 100
    v = [5.] * 120
    for delay in (0, 2):
      paused = simulate_pause(left, [0] * 120, v, 20, delay, False, dt)
      self.assertTrue(all(paused[:20]))
      # The timer counts down by repeated float subtraction, so it can end one step early
      self.assertAlmostEqual(sum(paused[20:]), delay / dt, delta=1)

  def test_fast_turn_never_pauses(self):
    self.assertFalse(any(simulate_pause([1] * 10, [0] * 10, [30.] * 10, 20, 3, False, 0.05)))


class TestBuildClip(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    params = {"BlinkerPauseLateralControl": b"1", "BlinkerLateralReengageDelay": b"2"}
    self.ch = read_channels([init_data(params)] + drive(SLOW_TURN))

  def test_clip_shape_and_privacy(self):
    clip, golden = build_clip(self.ch, 2., 22., 20., BlinkerSettings.from_params(self.ch.params))
    self.assertEqual(set(clip), CLIP_KEYS)
    self.assertEqual(clip["t"][0], 0.)
    self.assertEqual(clip["t"][-1], 20.)
    self.assertEqual(len(clip["t"]), 401)
    self.assertEqual(clip["recorded"], {"enabled": True, "minSpeed": 20, "reengageDelay": 2, "isMetric": False})
    self.assertEqual(clip["commit"], "0123456")
    for key in ("vEgo", "leftBlinker", "latActive"):
      self.assertEqual(len(clip[key]), len(clip["t"]))
    self.assertEqual([c["reengageDelay"] for c in golden["cases"]], list(DELAY_RANGE_S))

  def test_golden_matches_direct_simulation(self):
    clip, golden = build_clip(self.ch, 2., 22., 20., SETTINGS)
    case = golden["cases"][3]
    expected = simulate_pause(clip["leftBlinker"], clip["rightBlinker"], clip["vEgo"], SETTINGS.min_speed, 3, False, 0.05)
    self.assertEqual(case["paused"], [int(p) for p in expected])

  def test_window_outside_log(self):
    for start, end in ((-1., 5.), (5., 5.), (0., self.ch.duration + 5.)):
      with self.assertRaises(ValueError):
        build_clip(self.ch, start, end, 20., SETTINGS)
